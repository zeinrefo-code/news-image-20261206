// main.ts — deliver the 6 December 2026 front page to the grader.
//
// The entry is a single picture, entry.png: a newspaper front page
// summing up the world news of Sunday 6 December 2026. A U.S. F-16
// down near the Strait of Hormuz leads, with seven more of the day's
// stories below it. The picture ships inside this repository (JPEG
// bytes under the entry.png name, which the rules allow), so this
// program needs no network: it inspects the picture against the
// competition's limits and carries an exact copy to the output
// directory the grader reads.
//
// Usage:
//   MAKEFUN_OUTPUT_DIR=out node main.ts        # deliver to out/entry.png
//   node main.ts --check                       # validate only, write nothing
//   node main.ts --report                      # validate and print a JSON report
//   node main.ts --verify-twice               # prove two deliveries are byte-identical
//   node main.ts --sha256                      # print only the picture's sha256

import { createHash } from "node:crypto";
import { copyFile, mkdir, readFile, stat } from "node:fs/promises";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const PICTURE = "entry.png";
const PICTURE_PATH = join(HERE, PICTURE);

// Competition limits: at most 1 MiB, at most 1024 by 1024 pixels.
const MAX_BYTES = 1024 * 1024;
const MAX_SIDE = 1024;

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const JPEG_MAGIC = Buffer.from([0xff, 0xd8, 0xff]);

type Format = "png" | "jpeg";

function fail(message: string): never {
  console.error(`main.ts: ${message}`);
  process.exit(1);
}

function sha256Hex(bytes: Buffer): string {
  return createHash("sha256").update(bytes).digest("hex");
}

function detectFormat(bytes: Buffer): Format | null {
  if (bytes.subarray(0, 8).equals(PNG_MAGIC)) return "png";
  if (bytes.subarray(0, 3).equals(JPEG_MAGIC)) return "jpeg";
  return null;
}

// PNG: width and height are the two big-endian uint32s at offset 16.
function readPngSize(bytes: Buffer): [number, number] {
  if (bytes.length < 24) fail("PNG is too short to hold an IHDR chunk");
  return [bytes.readUInt32BE(16), bytes.readUInt32BE(20)];
}

// JPEG: walk the marker segments until the first SOF frame (0xC0 for
// baseline, 0xC2 for progressive); its height and width follow the
// length and precision bytes as big-endian uint16s.
function readJpegSize(bytes: Buffer): [number, number] {
  let offset = 2;
  while (offset + 9 < bytes.length) {
    if (bytes[offset] !== 0xff) fail("JPEG stream is not well formed");
    const marker = bytes[offset + 1];
    if (marker === 0xd8 || marker === 0x01 || (marker >= 0xd0 && marker <= 0xd7)) {
      offset += 2;
      continue;
    }
    if (marker === 0xd9 || marker === 0xda) break;
    const segmentLength = bytes.readUInt16BE(offset + 2);
    if (marker === 0xc0 || marker === 0xc2) {
      return [bytes.readUInt16BE(offset + 7), bytes.readUInt16BE(offset + 5)];
    }
    offset += 2 + segmentLength;
  }
  fail("no JPEG frame header found");
}

// A whole PNG ends with its IEND chunk; a whole JPEG ends with the
// 0xFFD9 end-of-image marker. Anything cut short before either is damaged.
function isWholeFile(bytes: Buffer, format: Format): boolean {
  if (format === "png") {
    return bytes.subarray(-12).toString("latin1").includes("IEND");
  }
  return bytes[bytes.length - 2] === 0xff && bytes[bytes.length - 1] === 0xd9;
}

interface Inspection {
  format: Format;
  bytes: number;
  width: number;
  height: number;
  sha256: string;
  problems: string[];
}

async function inspectPicture(): Promise<Inspection> {
  const bytes = await readFile(PICTURE_PATH).catch(() => {
    fail(`cannot read ${PICTURE} next to main.ts`);
    return Buffer.alloc(0);
  });
  const format = detectFormat(bytes);
  if (format === null) fail(`${PICTURE} is neither a PNG nor a JPEG`);
  const [width, height] = format === "png" ? readPngSize(bytes) : readJpegSize(bytes);
  const problems: string[] = [];
  if (width < 16 || height < 16) {
    problems.push(`${PICTURE} is only ${width}x${height}: too small to be a front page`);
  }
  if (width > MAX_SIDE || height > MAX_SIDE) {
    problems.push(`${PICTURE} is ${width}x${height}, over the 1024x1024 limit`);
  }
  if (bytes.length > MAX_BYTES) {
    problems.push(`${PICTURE} is ${bytes.length} bytes, over the 1 MiB limit`);
  }
  if (!isWholeFile(bytes, format)) {
    problems.push(`${PICTURE} is truncated: missing its end marker`);
  }
  return { format, bytes: bytes.length, width, height, sha256: sha256Hex(bytes), problems };
}

function destinationDir(): string {
  const envDir = process.env.MAKEFUN_OUTPUT_DIR;
  return envDir ? resolve(envDir) : resolve(HERE, "out");
}

// The competition runs the program twice and requires both runs to
// write the same bytes. --verify-twice proves that here: it inspects
// the picture twice and delivers it to two fresh directories, then
// compares every copy's hash. Any difference is a failure.
async function verifyTwice(): Promise<void> {
  const first = await inspectPicture();
  const second = await inspectPicture();
  if (first.sha256 !== second.sha256) {
    fail("inspection is not deterministic: two reads of the picture disagree");
  }
  const dirA = join(HERE, ".verify-a");
  const dirB = join(HERE, ".verify-b");
  await mkdir(dirA, { recursive: true });
  await mkdir(dirB, { recursive: true });
  const targetA = join(dirA, PICTURE);
  const targetB = join(dirB, PICTURE);
  await copyFile(PICTURE_PATH, targetA);
  await copyFile(PICTURE_PATH, targetB);
  const hashA = sha256Hex(await readFile(targetA));
  const hashB = sha256Hex(await readFile(targetB));
  if (hashA !== hashB || hashA !== first.sha256) {
    fail("two deliveries differ: the program is not deterministic");
  }
  console.log(
    `main.ts: deterministic delivery verified (${first.format}, ` +
      `${first.width}x${first.height}, ${first.bytes} bytes, ` +
      `sha256 ${first.sha256.slice(0, 16)}...)`,
  );
}

async function main(): Promise<void> {
  const flags = new Set(process.argv.slice(2));
  const report = await inspectPicture();
  if (report.problems.length > 0) {
    for (const problem of report.problems) console.error(`main.ts: ${problem}`);
    process.exit(1);
  }
  if (flags.has("--verify-twice")) {
    await verifyTwice();
    return;
  }
  if (flags.has("--sha256")) {
    console.log(report.sha256);
    return;
  }
  if (flags.has("--check")) {
    console.log(
      `main.ts: ${PICTURE} OK (${report.format}, ${report.width}x${report.height}, ` +
        `${report.bytes} bytes, sha256 ${report.sha256.slice(0, 16)}...)`,
    );
    return;
  }
  if (flags.has("--report")) {
    console.log(JSON.stringify(report, null, 2));
    return;
  }
  const dir = destinationDir();
  await mkdir(dir, { recursive: true });
  const dest = join(dir, PICTURE);
  await copyFile(PICTURE_PATH, dest);
  const delivered = await readFile(dest);
  if (sha256Hex(delivered) !== report.sha256) {
    fail(`copy at ${dest} does not match ${PICTURE}`);
  }
  const info = await stat(dest);
  console.log(
    `main.ts: wrote ${dest} (${report.format}, ${report.width}x${report.height}, ` +
      `${info.size} bytes, sha256 ${report.sha256.slice(0, 16)}...)`,
  );
}

await main();

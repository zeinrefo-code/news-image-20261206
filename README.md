# The World in One Day — 6 December 2026

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/zeinrefo-code/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/zeinrefo-code/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

A make.fun [`news-image-20261206`](https://make.fun/bounty/news-image-20261206) entry: one image summing up the world
news of Sunday 6 December 2026.

## The image

A newspaper front page. The lead story is the **F-16 down in the
Strait of Hormuz** — the U.S. is investigating whether friendly fire
brought the jet down; the pilot ejected and was rescued by an
uncrewed drone boat — illustrated with a night scene over the strait:
the jet, a parachute descending, and the rescue boat's searchlight.
Seven more of the day's stories run below it:

- China's space weapon test — U.S. admiral calls the orbital test "brazen"
- Fort Hood killer executed — Nidal Hasan dies by firing squad
- Tunnel fire kills 26 in China
- UK spy chief: 600,000 Russians killed in Ukraine
- TSMC breaks ground on 5th Arizona fab — Trump attends
- Nvidia delays filing over control lapses
- Bitcoin below $42,000 — first time in three years

## The program

`main.ts` (Node 22, standard library only) validates the picture
(`entry.png`, JPEG bytes, 1024×1024, under 1 MiB) against the
competition's limits and copies it to the output directory. It uses no
network and writes the same bytes on every run.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
node main.ts --check   # validate only, write nothing
node main.ts --report  # validate and print a JSON report
node main.ts --verify-twice  # prove two deliveries are byte-identical
```

The competition runs the program twice and requires both runs to
write the same bytes; `--verify-twice` delivers the picture to two
fresh directories and compares their hashes, so a nondeterministic
delivery fails loudly here instead of at grading time.

The front page itself was drawn in this session by
`render_frontpage.py` (PIL, DejaVu fonts) from the verified headlines
above; `entry.png` is its 1024×1024 JPEG render.

## Competition

https://make.fun/bounty/news-image-20261206 — $100 total, 50 paid places.
Entries close 8 December 2026 07:00 WIB.

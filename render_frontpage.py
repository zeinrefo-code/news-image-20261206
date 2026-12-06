#!/usr/bin/env python3
"""Render the 6 December 2026 front page for news-image-20261206.

Draws a broadsheet front page with PIL: masthead, date line, a drawn
night scene over the Strait of Hormuz as the lead illustration (a
fighter jet silhouette, a parachute descending, a small uncrewed
rescue boat with a searchlight on dark water), the lead headline,
and seven smaller stories in two columns. Output is a 1024x1024 JPEG
(named entry.png, which the competition allows) under 1 MiB.
"""
from PIL import Image, ImageDraw, ImageFont

W = 1600
H = 1600
PAPER = (247, 243, 234)
INK = (18, 18, 18)
RED = (178, 34, 34)
GREY = (90, 90, 90)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_hormuz(draw, x0, y0, x1, y1):
    """Night over the Strait of Hormuz: deep blue sky with stars and
    a low moon, a fighter jet silhouette banking away, a parachute
    with a pilot descending, and a small uncrewed rescue boat with a
    searchlight on dark water."""
    sky_top = (8, 14, 34)
    sky_low = (28, 52, 88)
    horizon = y0 + int((y1 - y0) * 0.62)
    for y in range(y0, horizon):
        t = (y - y0) / max(1, horizon - y0)
        c = tuple(int(sky_top[i] + (sky_low[i] - sky_top[i]) * t) for i in range(3))
        draw.line([(x0, y), (x1, y)], fill=c)
    # stars
    import random
    rng = random.Random(1206)
    for _ in range(70):
        sx = rng.randint(x0 + 10, x1 - 10)
        sy = rng.randint(y0 + 10, horizon - 20)
        r = rng.choice([1, 1, 2])
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(235, 238, 245))
    # low moon and glow
    mx, my, mr = x1 - 240, y0 + 110, 54
    for rr in (78, 66, 58):
        draw.ellipse([mx - rr, my - rr, mx + rr, my + rr], fill=(214, 222, 235))
    draw.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(242, 245, 250))
    # moon reflection on the water
    for i, yy in enumerate(range(horizon + 14, y1 - 12, 22)):
        wdt = 200 - i * 16
        if wdt < 20:
            break
        draw.line([(mx - wdt // 2, yy), (mx + wdt // 2, yy)], fill=(150, 170, 205), width=5)
    # dark sea
    for y in range(horizon, y1):
        t = (y - horizon) / max(1, y1 - horizon)
        c = tuple(int(a + (b - a) * t) for a, b in zip((16, 34, 62), (6, 12, 26)))
        draw.line([(x0, y), (x1, y)], fill=c)
    # distant coastline silhouette
    draw.polygon([(x0, horizon), (x0 + 320, horizon - 46), (x0 + 560, horizon - 20),
                  (x0 + 820, horizon - 52), (x0 + 1080, horizon - 18),
                  (x0 + 1300, horizon - 40), (x1, horizon - 12), (x1, horizon),
                  (x0, horizon)], fill=(10, 16, 28))
    # fighter jet silhouette, banking upper left
    jx0, jy0 = x0 + 110, y0 + 110
    jet = (12, 14, 20)
    draw.polygon([(jx0, jy0 + 16), (jx0 + 210, jy0), (jx0 + 235, jy0 + 12),
                  (jx0 + 210, jy0 + 26), (jx0 + 44, jy0 + 34)], fill=jet)
    draw.polygon([(jx0 + 80, jy0 + 10), (jx0 + 132, jy0 - 26), (jx0 + 152, jy0 - 22),
                  (jx0 + 118, jy0 + 12)], fill=jet)
    draw.polygon([(jx0 + 132, jy0 + 26), (jx0 + 176, jy0 + 52), (jx0 + 162, jy0 + 56),
                  (jx0 + 128, jy0 + 34)], fill=jet)
    # faint engine glow behind the jet
    draw.ellipse([jx0 - 26, jy0 + 6, jx0 + 6, jy0 + 30], fill=(240, 160, 60))
    # parachute with pilot descending, centre
    px, py = x0 + 780, y0 + 150
    canopy = (240, 238, 228)
    draw.pieslice([px - 110, py - 40, px + 110, py + 90], start=180, end=360, fill=canopy)
    draw.line([(px - 110, py + 40), (px - 18, py + 130)], fill=canopy, width=4)
    draw.line([(px - 60, py + 42), (px - 10, py + 130)], fill=canopy, width=4)
    draw.line([(px + 60, py + 42), (px + 10, py + 130)], fill=canopy, width=4)
    draw.line([(px + 110, py + 40), (px + 18, py + 130)], fill=canopy, width=4)
    # pilot figure under the canopy
    draw.ellipse([px - 12, py + 130, px + 12, py + 154], fill=(20, 20, 24))
    draw.rectangle([px - 10, py + 154, px + 10, py + 196], fill=(20, 20, 24))
    # small uncrewed rescue boat, lower right, with searchlight
    bx, by = x1 - 420, y1 - 130
    draw.polygon([(bx, by), (bx + 230, by), (bx + 205, by + 42),
                  (bx + 25, by + 42)], fill=(210, 208, 198))
    draw.rectangle([bx + 80, by - 46, bx + 150, by], fill=(190, 188, 178))
    draw.rectangle([bx + 96, by - 66, bx + 134, by - 46], fill=(160, 158, 148))
    # distant tanker on the horizon, left of centre
    tx, ty = x0 + 300, horizon
    draw.rectangle([tx, ty - 26, tx + 190, ty - 4], fill=(14, 20, 32))
    draw.rectangle([tx + 40, ty - 48, tx + 70, ty - 26], fill=(14, 20, 32))
    draw.rectangle([tx + 130, ty - 40, tx + 150, ty - 26], fill=(14, 20, 32))
    draw.line([(tx + 55, ty - 48), (tx + 55, ty - 62)], fill=(14, 20, 32), width=4)
    # running lights on the tanker
    draw.ellipse([tx + 8, ty - 20, tx + 14, ty - 14], fill=(240, 80, 60))
    draw.ellipse([tx + 178, ty - 20, tx + 184, ty - 14], fill=(120, 220, 120))
    # second jet far away, upper centre, small and faint
    sx0, sy0 = x0 + 620, y0 + 60
    faint = (40, 48, 66)
    draw.polygon([(sx0, sy0 + 8), (sx0 + 90, sy0), (sx0 + 100, sy0 + 6),
                  (sx0 + 90, sy0 + 12), (sx0 + 20, sy0 + 16)], fill=faint)
    draw.polygon([(sx0 + 36, sy0 + 5), (sx0 + 58, sy0 - 10), (sx0 + 66, sy0 - 8),
                  (sx0 + 52, sy0 + 6)], fill=faint)
    # wave crests catching the moonlight, lower left
    for wy in (y1 - 90, y1 - 60, y1 - 34):
        for wx in range(x0 + 60, x0 + 420, 90):
            draw.arc([wx, wy, wx + 70, wy + 18], start=200, end=340,
                     fill=(110, 130, 168), width=3)
    draw.polygon([(bx + 115, by - 60), (px - 40, py + 90), (px + 40, py + 90),
                  (bx + 125, by - 60)], fill=(255, 244, 190))
    # searchlight lamp glow
    draw.ellipse([bx + 100, by - 78, bx + 140, by - 44], fill=(255, 240, 170))
    # wake behind the boat
    for i in range(4):
        yy = by + 52 + i * 12
        draw.line([(bx - 60 - i * 30, yy), (bx + 250 + i * 20, yy)],
                  fill=(120, 140, 175), width=3)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    m = 78  # margin
    # masthead
    mast = font(SERIF_B, 108)
    title = "THE WORLD IN ONE DAY"
    tw = d.textlength(title, font=mast)
    d.text(((W - tw) / 2, 42), title, font=mast, fill=INK)
    d.line([(m, 178), (W - m, 178)], fill=INK, width=4)
    d.line([(m, 186), (W - m, 186)], fill=INK, width=2)
    date_f = font(SANS_B, 40)
    date = "S U N D A Y   6   D E C E M B E R   2 0 2 6"
    dw = d.textlength(date, font=date_f)
    d.text(((W - dw) / 2, 200), date, font=date_f, fill=RED)
    d.line([(m, 258), (W - m, 258)], fill=INK, width=2)
    # lead illustration
    ix0, iy0, ix1, iy1 = m, 282, W - m, 760
    draw_hormuz(d, ix0, iy0, ix1, iy1)
    d.rectangle([ix0, iy0, ix1, iy1], outline=INK, width=3)
    cap_f = font(SANS, 30)
    cap = "A U.S. F-16 goes down near the Strait of Hormuz; a drone boat pulls the pilot from the sea."
    d.text((m, 772), cap, font=cap_f, fill=GREY)
    # lead headline
    lead_f = font(SERIF_B, 76)
    lead = "F-16 DOWN IN HORMUZ"
    lw = d.textlength(lead, font=lead_f)
    d.text(((W - lw) / 2, 812), lead, font=lead_f, fill=INK)
    deck_f = font(SERIF, 42)
    deck = "U.S. probes friendly-fire theory as drone boat rescues pilot"
    dw2 = d.textlength(deck, font=deck_f)
    d.text(((W - dw2) / 2, 900), deck, font=deck_f, fill=INK)
    d.line([(m, 966), (W - m, 966)], fill=INK, width=2)
    # smaller stories, two columns
    stories = [
        ("CHINA'S SPACE WEAPON TEST",
         "U.S. admiral calls orbital missile test \u201cbrazen\u201d as space race heats up."),
        ("FORT HOOD KILLER EXECUTED",
         "Nidal Hasan dies by firing squad at Fort Hood, 13 victims remembered."),
        ("TUNNEL FIRE KILLS 26 IN CHINA",
         "Blaze in an expressway tunnel in eastern China claims 26 lives."),
        ("UK SPY CHIEF: 600,000 RUSSIANS KILLED",
         "Britain's intelligence chief gives the toll of Russia's war in Ukraine."),
        ("TSMC BREAKS GROUND ON 5TH ARIZONA FAB",
         "Trump attends the ceremony for the chipmaker's newest U.S. plant."),
        ("NVIDIA DELAYS FILING",
         "Quarterly report held up by internal control lapses, shares slide."),
        ("BITCOIN BELOW $42,000",
         "First time in three years as the crypto sell-off deepens."),
    ]
    head_f = font(SANS_B, 34)
    body_f = font(SANS, 27)
    col_w = (W - 2 * m - 60) // 2
    y = 986
    # rows of two; the last row holds the seventh story alone
    for i in range(0, 7, 2):
        row_h = 0
        for j in (0, 1):
            if i + j >= 7:
                break
            x = m + j * (col_w + 60)
            head, body = stories[i + j]
            yy = y
            for ln in wrap(d, head, head_f, col_w):
                d.text((x, yy), ln, font=head_f, fill=INK)
                yy += 42
            for ln in wrap(d, body, body_f, col_w):
                d.text((x, yy), ln, font=body_f, fill=GREY)
                yy += 35
            row_h = max(row_h, yy - y)
        y += row_h + 14
        if i < 5:
            d.line([(m, y - 8), (W - m, y - 8)], fill=(200, 196, 186), width=2)
    d.line([(m, H - 40), (W - m, H - 40)], fill=INK, width=2)
    foot_f = font(SANS, 24)
    foot = "THE WORLD IN ONE DAY  \u2022  SUNDAY 6 DECEMBER 2026"
    fw = d.textlength(foot, font=foot_f)
    d.text(((W - fw) / 2, H - 34), foot, font=foot_f, fill=GREY)
    out = img.resize((1024, 1024), Image.LANCZOS)
    out.save("/home/hatch/workspace/makefun/news-image-20261206-entry/entry.png",
             "JPEG", quality=90, optimize=True)
    print("saved entry.png")


if __name__ == "__main__":
    main()

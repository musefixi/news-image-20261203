#!/usr/bin/env python3
"""Draw the news poster for Thursday 3 December 2026.

Builds entry.png (1024x1024, newsprint front-page style) with Pillow:
one masthead naming the day, one lead story, and four more stories in a
2x2 grid, each with a small drawn pictogram. Run it from anywhere:

    python3 generate.py            # writes entry.png beside this file

Every story below was first reported on 3 December 2026 (checked against
same-day news round-ups and wire reports that morning):
  1. Kim Jong Un arrives in Beijing for his first state visit to China
     in 15 years and meets Xi Jinping.
  2. A migrant boat capsizes off Mauritania; at least 224 people are
     reported dead.
  3. India's Lok Sabha passes the Delimitation Bill, 363-166: 850 seats
     and a 33% women's quota.
  4. A magnitude 7.5 earthquake strikes near Alaska's Aleutian Islands
     and a tsunami warning is issued.
  5. A UN inquiry finds reasonable grounds to believe Israel committed
     war crimes in Lebanon.
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (26, 26, 26)
RED = (176, 42, 32)
NAVY = (31, 58, 95)
GREY = (110, 105, 95)
PANEL = (255, 252, 245)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap returning a list of lines fitting `width` px."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_train(d, x, y, s):
    """Armoured train arriving: body, windows, wheels, two small flags."""
    # flags on poles
    d.line([(x + 18 * s, y), (x + 18 * s, y - 26 * s)], fill=RED, width=3)
    d.polygon([(x + 18 * s, y - 26 * s), (x + 38 * s, y - 21 * s),
               (x + 18 * s, y - 16 * s)], fill=RED)
    d.line([(x + 118 * s, y), (x + 118 * s, y - 26 * s)], fill=NAVY, width=3)
    d.polygon([(x + 118 * s, y - 26 * s), (x + 138 * s, y - 21 * s),
               (x + 118 * s, y - 16 * s)], fill=NAVY)
    # body
    d.rounded_rectangle([x, y, x + 150 * s, y + 52 * s], radius=8 * s,
                        fill=NAVY)
    d.rounded_rectangle([x + 118 * s, y + 8 * s, x + 146 * s, y + 44 * s],
                        radius=6 * s, fill=RED)
    for i in range(4):
        wx = x + (10 + i * 26) * s
        d.rectangle([wx, y + 12 * s, wx + 18 * s, y + 30 * s],
                    fill=(255, 240, 180))
    d.line([(x, y + 40 * s), (x + 150 * s, y + 40 * s)], fill=PAPER, width=2)
    for wx in (x + 30 * s, x + 120 * s):
        d.ellipse([wx - 8 * s, y + 50 * s, wx + 8 * s, y + 66 * s],
                  fill=INK)
    d.line([(x - 10 * s, y + 66 * s), (x + 160 * s, y + 66 * s)],
           fill=INK, width=3)


def draw_boat(d, x, y, s):
    """Small boat on heavy waves."""
    d.polygon([(x, y), (x + 120 * s, y), (x + 100 * s, y + 26 * s),
               (x + 20 * s, y + 26 * s)], fill=RED)
    d.line([(x + 60 * s, y), (x + 60 * s, y - 34 * s)], fill=INK, width=3)
    d.polygon([(x + 60 * s, y - 34 * s), (x + 88 * s, y - 26 * s),
               (x + 60 * s, y - 18 * s)], fill=NAVY)
    for i, wy in enumerate((y + 44 * s, y + 62 * s)):
        pts = []
        for px in range(0, 141, 10):
            import math
            pts.append((x + px * s, wy + math.sin((px + i * 40) / 18.0) * 6 * s))
        d.line(pts, fill=NAVY, width=3)


def draw_parliament(d, x, y, s):
    """Dome with columns, a parliament building in miniature."""
    d.pieslice([x + 30 * s, y - 6 * s, x + 90 * s, y + 54 * s], 180, 360,
               fill=NAVY)
    d.rectangle([x + 56 * s, y - 22 * s, x + 64 * s, y - 4 * s], fill=NAVY)
    d.ellipse([x + 53 * s, y - 28 * s, x + 67 * s, y - 16 * s], fill=RED)
    d.rectangle([x + 10 * s, y + 34 * s, x + 110 * s, y + 42 * s], fill=NAVY)
    for i in range(5):
        cx = x + (18 + i * 21) * s
        d.rectangle([cx, y + 42 * s, cx + 8 * s, y + 70 * s], fill=INK)
    d.rectangle([x + 6 * s, y + 70 * s, x + 114 * s, y + 76 * s], fill=INK)


def draw_quake(d, x, y, s):
    """Seismograph zigzag over two peaks."""
    d.polygon([(x, y + 60 * s), (x + 45 * s, y + 10 * s),
               (x + 75 * s, y + 60 * s)], fill=(150, 150, 150))
    d.polygon([(x + 55 * s, y + 60 * s), (x + 95 * s, y + 22 * s),
               (x + 130 * s, y + 60 * s)], fill=(120, 120, 120))
    d.line([(x, y + 60 * s), (x + 130 * s, y + 60 * s)], fill=INK, width=3)
    zig = [(x, y - 18 * s), (x + 15 * s, y - 18 * s), (x + 24 * s, y - 38 * s),
           (x + 34 * s, y - 2 * s), (x + 44 * s, y - 26 * s),
           (x + 54 * s, y - 12 * s), (x + 64 * s, y - 30 * s),
           (x + 74 * s, y - 8 * s), (x + 88 * s, y - 22 * s),
           (x + 100 * s, y - 18 * s), (x + 130 * s, y - 18 * s)]
    d.line(zig, fill=RED, width=4)


def draw_scales(d, x, y, s):
    """Scales of justice."""
    d.line([(x + 60 * s, y - 30 * s), (x + 60 * s, y + 62 * s)], fill=INK,
           width=4)
    d.line([(x + 8 * s, y - 22 * s), (x + 112 * s, y - 22 * s)], fill=INK,
           width=4)
    d.line([(x + 60 * s, y - 38 * s), (x + 60 * s, y - 22 * s)], fill=INK,
           width=4)
    d.ellipse([x + 54 * s, y - 44 * s, x + 66 * s, y - 32 * s], fill=RED)
    for cx in (x + 8 * s, x + 112 * s):
        d.line([(cx, y - 22 * s), (cx, y + 8 * s)], fill=INK, width=3)
        d.pieslice([cx - 22 * s, y + 8 * s, cx + 22 * s, y + 40 * s], 0, 180,
                   fill=NAVY)
    d.line([(x + 30 * s, y + 62 * s), (x + 90 * s, y + 62 * s)], fill=INK,
           width=4)


def story_cell(d, box, art, kicker, headline, body):
    """One grid cell: pictogram on the left, kicker + headline + body."""
    x0, y0, x1, y1 = box
    d.rectangle(box, outline=INK, width=2, fill=PANEL)
    ax, ay = x0 + 24, y0 + 58
    art(d, ax, ay, 0.8)
    tx = x0 + 158
    tw = x1 - tx - 18
    d.text((tx, y0 + 16), kicker, font=font(SANS_B, 18), fill=RED)
    hl = font(SANS_B, 28)
    y = y0 + 42
    for line in wrap(d, headline, hl, tw):
        d.text((tx, y), line, font=hl, fill=INK)
        y += 34
    bf = font(SANS, 20)
    y += 6
    for line in wrap(d, body, bf, tw):
        d.text((tx, y), line, font=bf, fill=(60, 58, 52))
        y += 26


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead
    d.text((W // 2, 26), "THE WORLD IN ONE DAY", font=font(SERIF_B, 62),
           fill=INK, anchor="ma")
    d.line([(48, 108), (W - 48, 108)], fill=INK, width=3)
    d.text((W // 2, 122), "THURSDAY  ·  3 DECEMBER 2026",
           font=font(SANS_B, 34), fill=RED, anchor="ma")
    d.text((W // 2, 166), "Five stories from around the globe, in one picture",
           font=font(SERIF, 24), fill=GREY, anchor="ma")
    d.line([(48, 204), (W - 48, 204)], fill=INK, width=2)
    d.line([(48, 209), (W - 48, 209)], fill=INK, width=1)

    # Lead story: Kim in Beijing
    d.rectangle([48, 226, W - 48, 424], outline=INK, width=2, fill=PANEL)
    draw_train(d, 78, 300, 1.0)
    lx = 268
    d.text((lx, 244), "DIPLOMACY  ·  BEIJING", font=font(SANS_B, 22),
           fill=RED)
    d.text((lx, 272), "KIM IN BEIJING", font=font(SANS_B, 54), fill=INK)
    lead = ("Kim Jong Un arrives by armoured train for his first state "
            "visit to China in 15 years; Xi Jinping welcomes him.")
    y = 334
    for line in wrap(d, lead, font(SANS, 23), W - 48 - lx - 24):
        d.text((lx, y), line, font=font(SANS, 23), fill=(60, 58, 52))
        y += 30

    # Grid of four
    cells = [
        (draw_boat, "DISASTER  ·  MAURITANIA",
         "HUNDREDS FEARED DEAD AT SEA",
         "A migrant boat capsizes off Mauritania; at least 224 people are "
         "reported dead."),
        (draw_parliament, "POLITICS  ·  INDIA",
         "INDIA VOTES FOR BIGGER PARLIAMENT",
         "Lok Sabha passes the Delimitation Bill 363-166: 850 seats, "
         "33% women's quota."),
        (draw_quake, "EARTHQUAKE  ·  ALASKA",
         "7.5 QUAKE SHAKES THE ALEUTIANS",
         "A magnitude 7.5 quake strikes near Alaska's Aleutian Islands; "
         "tsunami warning issued."),
        (draw_scales, "UN INQUIRY  ·  LEBANON",
         "UN: WAR-CRIME GROUNDS IN LEBANON",
         "UN inquiry: reasonable grounds to believe Israel committed war "
         "crimes in Lebanon."),
    ]
    gx, gy = 48, 436
    cw, chh, gap = 458, 256, 12
    for i, (art, kicker, headline, body) in enumerate(cells):
        cx = gx + (i % 2) * (cw + gap)
        cy = gy + (i // 2) * (chh + gap)
        story_cell(d, (cx, cy, cx + cw, cy + chh), art, kicker, headline,
                   body)

    # Footer
    d.line([(48, 972), (W - 48, 972)], fill=INK, width=1)
    d.text((W // 2, 982),
           "All five stories first reported on 3 December 2026  ·  "
           "Sources: major world news wires",
           font=font(SANS, 18), fill=GREY, anchor="ma")

    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} ({os.path.getsize(OUT)} bytes)")


if __name__ == "__main__":
    main()

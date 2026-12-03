#!/usr/bin/env python3
"""Render a 1024x1024 newsprint front page summing up 3 December 2026.

Deterministic: no randomness, no timestamps, fixed fonts and geometry.
Run:  python3 generate.py [--out PATH]   (default: entry.png next to this file)
"""

import argparse
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 227)
INK = (25, 25, 25)
MUTED = (90, 84, 72)
RED = (166, 30, 30)
NAVY = (22, 50, 79)
GOLD = (200, 162, 74)
RULE = (25, 25, 25)
LIGHT = (233, 226, 208)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_MAST = font("DejaVuSerif-Bold.ttf", 58)
F_MAST_SUB = font("DejaVuSans.ttf", 17)
F_KICK = font("DejaVuSans-Bold.ttf", 15)
F_HEAD = font("DejaVuSerif-Bold.ttf", 30)
F_HEAD_LEAD = font("DejaVuSerif-Bold.ttf", 36)
F_BODY = font("DejaVuSans.ttf", 17)
F_FOOT = font("DejaVuSans.ttf", 14)


def wrap(draw, text, fnt, max_w):
    """Wrap text to a pixel width; returns list of lines."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        cur = ""
        for w in words:
            trial = (cur + " " + w).strip()
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def draw_text_block(draw, x, y, text, fnt, max_w, leading, fill=INK):
    lines = wrap(draw, text, fnt, max_w)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def panel(draw, x, y, w, h, kicker, headline, body, head_font, body_w):
    draw.rectangle([x, y, x + w, y + h], outline=RULE, width=2)
    draw.text((x + 14, y + 10), kicker, font=F_KICK, fill=RED)
    draw.line([x + 14, y + 34, x + w - 14, y + 34], fill=RULE, width=1)
    hy = draw_text_block(draw, x + 14, y + 44, headline, head_font, w - 28,
                         int(head_font.size * 1.12))
    draw_text_block(draw, x + 14, hy + 6, body, F_BODY, body_w, 23)
    return y + h


def draw_satellite(draw, x, y, w, h):
    # orbit ring
    draw.ellipse([x + 6, y + 4, x + w - 6, y + h - 4], outline=NAVY, width=3)
    for sx, sy in [(x + 22, y + 18), (x + w - 30, y + 30), (x + 40, y + h - 26),
                   (x + w - 44, y + h - 20), (x + w // 2, y + 10)]:
        draw.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=GOLD)
    # solar panels
    cx, cy = x + w // 2, y + h // 2
    draw.rectangle([cx - 78, cy - 12, cx - 26, cy + 12], fill=NAVY,
                   outline=INK, width=2)
    draw.rectangle([cx + 26, cy - 12, cx + 78, cy + 12], fill=NAVY,
                   outline=INK, width=2)
    for gx in range(cx - 78, cx - 26, 13):
        draw.line([gx, cy - 12, gx, cy + 12], fill=(120, 150, 190), width=1)
    for gx in range(cx + 26, cx + 78, 13):
        draw.line([gx, cy - 12, gx, cy + 12], fill=(120, 150, 190), width=1)
    # body + dish
    draw.rectangle([cx - 26, cy - 18, cx + 26, cy + 18], fill=GOLD,
                   outline=INK, width=2)
    draw.polygon([(cx, cy + 18), (cx - 14, cy + 34), (cx + 14, cy + 34)],
                 fill=RED, outline=INK)


def draw_wall(draw, x, y, w, h):
    # demolished wall: two rows of stacked blocks, one toppled
    bw, bh = 44, 15
    rows = 2
    for r in range(rows):
        off = (bw // 2) if r % 2 else 0
        for c in range(6):
            bx = x + off + c * (bw + 4)
            by = y + h - (r + 1) * (bh + 4)
            if bx + bw > x + w - 80:
                continue
            draw.rectangle([bx, by, bx + bw, by + bh], fill=LIGHT,
                           outline=INK, width=2)
    # toppled block + dust
    draw.rectangle([x + w - 62, y + h - 16, x + w - 18, y + h - 1],
                   fill=MUTED, outline=INK, width=2)
    for dx, dy in [(x + 14, y + 6), (x + 40, y + 2), (x + 66, y + 10)]:
        draw.ellipse([dx, dy, dx + 7, dy + 7], fill=GOLD)


def draw_flags(draw, x, y, w, h):
    # US flag (left) and Syrian flag (right) on poles
    fx, fy, fw, fh = x + 8, y + 4, 88, 44
    for i in range(7):
        col = RED if i % 2 == 0 else PAPER
        draw.rectangle([fx, fy + i * (fh // 7), fx + fw,
                        fy + (i + 1) * (fh // 7)], fill=col)
    draw.rectangle([fx, fy, fx + 36, fy + 22], fill=NAVY)
    for sx in range(5):
        for sy in range(3):
            draw.ellipse([fx + 4 + sx * 6, fy + 4 + sy * 6,
                          fx + 7 + sx * 6, fy + 7 + sy * 6], fill=PAPER)
    draw.line([fx, fy, fx, fy + fh + 12], fill=INK, width=3)
    # Syrian flag: red / white / green with three stars
    gx, gy = x + w - 96, fy
    for i, col in enumerate([RED, PAPER, (0, 122, 61)]):
        draw.rectangle([gx, gy + i * (fh // 3), gx + fw,
                        gy + (i + 1) * (fh // 3)], fill=col, outline=INK)
    for sx in range(3):
        cx = gx + 16 + sx * 28
        cy = gy + fh // 2
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED)
    draw.line([gx, gy, gx, gy + fh + 12], fill=INK, width=3)


def draw_chart(draw, x, y, w, h):
    # PMI line falling from 51.7 to 50.9, threshold 50 dashed
    pad = 12
    x0, x1 = x + pad, x + w - pad
    y0, y1 = y + 12, y + h - 10
    # threshold line at 50 (value range 50.0..52.0 mapped to y1..y0)
    def vy(v):
        return y1 - (v - 50.0) / 2.0 * (y1 - y0)
    ty = vy(50.0)
    for dx in range(x0, x1, 10):
        draw.line([dx, ty, dx + 5, ty], fill=RED, width=2)
    draw.text((x0 + 2, ty - 15), "50 = no change", font=F_FOOT, fill=RED)
    pts = [(x0, vy(51.7)), (x0 + (x1 - x0) // 3, vy(51.4)),
           (x0 + 2 * (x1 - x0) // 3, vy(51.1)), (x1, vy(50.9))]
    draw.line(pts, fill=NAVY, width=4, joint="curve")
    for px, py in pts:
        draw.ellipse([px - 5, py - 5, px + 5, py + 5], fill=NAVY,
                     outline=INK, width=1)
    draw.text((x0, y0 - 11), "51.7", font=F_FOOT, fill=INK)
    draw.text((x1 - 34, vy(50.9) - 17), "50.9", font=F_FOOT, fill=NAVY)


def draw_court(draw, x, y, w, h):
    # courthouse: pediment + columns + scales
    cx = x + w // 2 - 30
    draw.polygon([(cx - 56, y + 4), (cx + 56, y + 4), (cx, y + 18)],
                 fill=GOLD, outline=INK, width=2)
    draw.rectangle([cx - 62, y + 18, cx + 62, y + 24], fill=INK)
    for i in range(3):
        colx = cx - 40 + i * 40
        draw.rectangle([colx - 7, y + 24, colx + 7, y + h - 10], fill=PAPER,
                       outline=INK, width=2)
    draw.rectangle([cx - 68, y + h - 10, cx + 68, y + h - 4], fill=INK)
    # scales
    sx = x + w - 40
    sy = y + h - 12
    draw.line([sx, y + 20, sx, sy], fill=INK, width=2)
    draw.line([sx - 16, y + 24, sx + 16, y + 24], fill=INK, width=2)
    draw.polygon([(sx - 16, y + 24), (sx - 24, sy - 4), (sx - 8, sy - 4)],
                 outline=INK, width=2)
    draw.polygon([(sx + 16, y + 24), (sx + 8, sy - 4), (sx + 24, sy - 4)],
                 outline=INK, width=2)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.line([36, 26, W - 36, 26], fill=RULE, width=3)
    d.text((36, 36), "THE WORLD IN ONE IMAGE", font=F_MAST, fill=INK)
    d.text((36, 106), "THURSDAY 3 DECEMBER 2026  ·  FIVE STORIES  ·  ONE PAGE",
           font=F_MAST_SUB, fill=MUTED)
    d.line([36, 136, W - 36, 136], fill=RULE, width=3)

    # ---- lead story: Germany space defence ----
    lx, ly, lw, lh = 36, 150, 952, 216
    d.rectangle([lx, ly, lx + lw, ly + lh], outline=RULE, width=2)
    d.text((lx + 16, ly + 12), "EUROPE · DEFENCE", font=F_KICK, fill=RED)
    d.line([lx + 16, ly + 38, lx + 560, ly + 38], fill=RULE, width=1)
    hy = draw_text_block(d, lx + 16, ly + 50,
                         "GERMANY PLANS €6.7BN SPACE DEFENCE SHIELD",
                         F_HEAD_LEAD, 540, 41)
    draw_text_block(d, lx + 16, hy + 8,
                    "Berlin will put a €6.7 billion ($7.3bn) package to "
                    "parliament to harden the armed forces' space "
                    "capabilities and deter hostile acts in orbit, German "
                    "media report.",
                    F_BODY, 540, 23)
    draw_satellite(d, lx + 600, ly + 30, 330, 160)

    # ---- row 2: West Bank + Syria ----
    y2, h2 = 382, 268
    w2 = 466
    # West Bank
    panel(d, 36, y2, w2, h2, "WEST BANK",
          "ISRAELI TROOPS RAZE SIX SETTLER OUTPOSTS",
          "Israel's army dismantled six unauthorised settler outposts "
          "near Ramallah and arrested 13 settlers in a rare crackdown.",
          F_HEAD, w2 - 28)
    draw_wall(d, 36 + 16, y2 + 198, w2 - 32, 58)
    # Syria
    panel(d, 522, y2, w2, h2, "WASHINGTON · DAMASCUS",
          "TRUMP CLEARS SYRIA FOR US MILITARY AID",
          "President Trump cleared Syria to receive US military aid, a "
          "Federal Register filing showed, in a step to normalise ties "
          "after Assad's fall.",
          F_HEAD, w2 - 28)
    draw_flags(d, 522 + 16, y2 + 192, w2 - 32, 64)

    # ---- row 3: Japan PMI + Epstein ----
    y3, h3 = 666, 268
    panel(d, 36, y3, w2, h3, "ECONOMY · ASIA",
          "JAPAN SERVICES PMI HITS SIX-MONTH LOW",
          "Japan's services PMI eased to 50.9 in November from 51.7, "
          "S&P Global said, with business confidence at its lowest "
          "since the early pandemic.",
          F_HEAD, w2 - 28)
    draw_chart(d, 36 + 16, y3 + 194, w2 - 32, 62)
    panel(d, 522, y3, w2, h3, "US COURTS",
          "EPSTEIN'S $35M SETTLEMENT APPROVED",
          "A US judge approved a $35 million settlement for Jeffrey "
          "Epstein's estate over claims two advisers aided his sex "
          "trafficking.",
          F_HEAD, w2 - 28)
    draw_court(d, 522 + 16, y3 + 194, w2 - 32, 62)

    # ---- footer ----
    d.line([36, 952, W - 36, 952], fill=RULE, width=2)
    d.text((36, 964),
           "Sources: Reuters World News Summary & Reuters Markets, 3 December 2026.",
           font=F_FOOT, fill=MUTED)
    d.text((36, 984),
           "Drawn entirely with code (Python + Pillow). Deterministic: the same bytes, every run.",
           font=F_FOOT, fill=MUTED)
    return img


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(here, "entry.png"))
    args = ap.parse_args()
    img = build()
    img.save(args.out, format="PNG")
    print("wrote", args.out, img.size)


if __name__ == "__main__":
    main()

# render.py — draw "4 December 2026 in one image" (1024x1024 PNG).
#
# A newspaper front page: navy masthead naming the day, six story panels
# in two rows of three (each with a flat pictogram, a kicker, a headline
# and a one-line caption), and a navy "ALSO TODAY" footer strip.
#
# Deterministic: no random numbers, no timestamps, no network. The same
# script always produces the same PNG bytes. Run: python3 render.py
# (writes entry.png next to this file and prints its size + sha256).

import hashlib
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

PAPER = (247, 242, 231)      # warm off-white newsprint
INK = (18, 24, 38)           # near-black for body text
NAVY = (20, 38, 74)          # masthead / footer band
NAVY_DARK = (12, 24, 50)
GOLD = (201, 162, 39)        # rules and the ALSO TODAY label
RED = (178, 34, 34)          # kicker / accents
GREY = (90, 96, 110)         # secondary text
LINE = (200, 192, 172)       # hairline rules
CELL_BG = (255, 255, 255)    # story cells
TINT = (235, 230, 218)       # pictogram band
ORANGE = (214, 110, 30)      # flame / chart accent
GREEN = (46, 125, 70)        # olive leaves

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap using real font metrics."""
    words = text.split()
    lines, cur = [], ""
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


def centered(draw, text, fnt, y, fill, cx=W // 2):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)


# ---- pictograms: small flat drawings, one per story ---------------------

def icon_ship(draw, x, y, s):
    """Tanker on waves inside a square of side s at (x, y)."""
    hull = [(x + 8, y + s * 0.52), (x + s - 8, y + s * 0.52),
            (x + s - 22, y + s * 0.78), (x + 22, y + s * 0.78)]
    draw.polygon(hull, fill=NAVY)
    draw.rectangle([x + 22, y + s * 0.30, x + 48, y + s * 0.52], fill=RED)
    draw.rectangle([x + 52, y + s * 0.34, x + 76, y + s * 0.52], fill=GOLD)
    draw.rectangle([x + 80, y + s * 0.30, x + 104, y + s * 0.52], fill=(70, 110, 140))
    draw.rectangle([x + s - 30, y + s * 0.18, x + s - 24, y + s * 0.52], fill=INK)
    for wy, ww in ((0.86, 0.9), (0.93, 0.7)):
        x0 = x + (s - s * ww) / 2
        draw.arc([x0, y + s * wy - 6, x0 + s * ww, y + s * wy + 6],
                 200, 340, fill=(70, 110, 140), width=3)


def icon_candle(draw, x, y, s):
    """A lit candle: flame above a white pillar."""
    draw.ellipse([x + s * 0.28, y + s * 0.06, x + s * 0.72, y + s * 0.42],
                 fill=(244, 196, 120))
    flame = [(x + s * 0.5, y + s * 0.10), (x + s * 0.64, y + s * 0.32),
             (x + s * 0.56, y + s * 0.44), (x + s * 0.44, y + s * 0.44),
             (x + s * 0.36, y + s * 0.32)]
    draw.polygon(flame, fill=ORANGE)
    draw.rectangle([x + s * 0.38, y + s * 0.46, x + s * 0.62, y + s * 0.88],
                   fill=(250, 250, 246), outline=LINE)
    draw.rectangle([x + s * 0.30, y + s * 0.88, x + s * 0.70, y + s * 0.94],
                   fill=GREY)


def icon_shield(draw, x, y, s):
    """Shield with an olive branch."""
    shield = [(x + s * 0.5, y + s * 0.08), (x + s * 0.86, y + s * 0.22),
              (x + s * 0.86, y + s * 0.55), (x + s * 0.5, y + s * 0.92),
              (x + s * 0.14, y + s * 0.55), (x + s * 0.14, y + s * 0.22)]
    draw.polygon(shield, fill=NAVY)
    draw.line([x + s * 0.32, y + s * 0.72, x + s * 0.66, y + s * 0.30],
              fill=GREEN, width=4)
    for lx, ly in ((0.40, 0.58), (0.50, 0.48), (0.58, 0.38)):
        draw.ellipse([x + s * lx - 7, y + s * ly - 4,
                      x + s * lx + 9, y + s * ly + 5], fill=GREEN)
    draw.ellipse([x + s * 0.62, y + s * 0.62, x + s * 0.70, y + s * 0.70],
                 fill=(255, 255, 255))


def icon_chip(draw, x, y, s):
    """A microchip with pins."""
    draw.rectangle([x + s * 0.22, y + s * 0.22, x + s * 0.78, y + s * 0.78],
                   fill=INK)
    draw.rectangle([x + s * 0.38, y + s * 0.38, x + s * 0.62, y + s * 0.62],
                   fill=GOLD)
    for i in range(3):
        off = 0.30 + i * 0.20
        draw.rectangle([x + s * 0.10, y + s * off, x + s * 0.22, y + s * off + 0.08],
                       fill=GREY)
        draw.rectangle([x + s * 0.78, y + s * off, x + s * 0.90, y + s * off + 0.08],
                       fill=GREY)
        draw.rectangle([x + s * off, y + s * 0.10, x + s * off + 0.08, y + s * 0.22],
                       fill=GREY)
        draw.rectangle([x + s * off, y + s * 0.78, x + s * off + 0.08, y + s * 0.90],
                       fill=GREY)


def icon_document(draw, x, y, s):
    """A signed document with a gold seal."""
    draw.rectangle([x + s * 0.26, y + s * 0.10, x + s * 0.70, y + s * 0.90],
                   fill=(255, 255, 255), outline=INK, width=2)
    draw.polygon([(x + s * 0.70, y + s * 0.10), (x + s * 0.86, y + s * 0.26),
                  (x + s * 0.70, y + s * 0.26)], fill=LINE)
    for i, ly in enumerate((0.28, 0.42, 0.56)):
        draw.line([x + s * 0.34, y + s * ly, x + s * 0.62, y + s * ly],
                  fill=GREY, width=3)
    draw.ellipse([x + s * 0.56, y + s * 0.66, x + s * 0.78, y + s * 0.88],
                 fill=GOLD, outline=RED, width=2)
    draw.line([x + s * 0.16, y + s * 0.86, x + s * 0.40, y + s * 0.62],
              fill=RED, width=4)


def icon_chart(draw, x, y, s):
    """Bars rising with an arrow."""
    base = y + s * 0.86
    draw.line([x + s * 0.12, base, x + s * 0.92, base], fill=INK, width=3)
    draw.line([x + s * 0.12, base, x + s * 0.12, y + s * 0.10], fill=INK, width=3)
    heights = (0.22, 0.38, 0.55)
    colors = (NAVY, GOLD, RED)
    for i, (hh, col) in enumerate(zip(heights, colors)):
        bx = x + s * (0.24 + i * 0.24)
        draw.rectangle([bx, base - s * hh, bx + s * 0.14, base], fill=col)
    pts = [(x + s * 0.20, y + s * 0.62), (x + s * 0.44, y + s * 0.44),
           (x + s * 0.62, y + s * 0.52), (x + s * 0.86, y + s * 0.18)]
    draw.line(pts, fill=ORANGE, width=4, joint="curve")
    draw.polygon([(x + s * 0.86, y + s * 0.18), (x + s * 0.74, y + s * 0.20),
                  (x + s * 0.84, y + s * 0.32)], fill=ORANGE)


ICONS = (icon_ship, icon_candle, icon_shield, icon_chip, icon_document, icon_chart)

STORIES = [
    ("MIDDLE EAST · HORMUZ",
     "Iran takes US blockade to the UN",
     "Tehran asks the UN to lift the naval blockade; drones hit a US "
     "Patriot radar in Bahrain; more tankers strike mines."),
    ("EUROPE · UKRAINE",
     "Kyiv mourns 13 killed",
     "Day of mourning for 13 killed in 2–3 Dec strikes, flags at "
     "half-mast. Berlin summons Russia's envoy, pledges more missiles."),
    ("MIDDLE EAST · GAZA",
     "Gaza force outlined: 500 troops",
     "A US general outlines a possible deployment — about 500 "
     "international troops could arrive within 60 days."),
    ("UNITED STATES · TECH",
     "Huang admits chip smuggling",
     "Nvidia's chief tells the Senate AI chips were smuggled into "
     "China, under bipartisan questioning."),
    ("UNITED STATES",
     "Trump signs permitting bill",
     "Bipartisan affordability and jobs act speeds energy permits. "
     "TSMC breaks ground on a $265bn Arizona fab."),
    ("ASIA · ECONOMY",
     "India hikes rates by half a point",
     "Reserve Bank surprises: repo 5.50% to 6.25% as inflation "
     "tops the 6% ceiling."),
]

ALSO_TODAY = [
    "González returns to Venezuela",
    "Kim home by train after China visit",
    "Sara Duterte takes the stand",
    "Bolton faces sentencing in Maryland",
]


def draw_panel(draw, x, y, pw, ph, kicker, headline, caption, icon_fn):
    draw.rectangle([x, y, x + pw, y + ph], fill=CELL_BG, outline=LINE, width=1)
    # Pictogram band.
    draw.rectangle([x + 1, y + 1, x + pw - 1, y + 118], fill=TINT)
    icon_fn(draw, x + (pw - 118) // 2, y + 8, 110)
    draw.line([x + 1, y + 118, x + pw - 1, y + 118], fill=LINE, width=1)
    # Kicker, headline, caption.
    tx = x + 16
    tw = pw - 32
    draw.text((tx, y + 130), kicker, font=font(SANS_B, 15), fill=RED)
    head_lines = wrap(draw, headline, font(SERIF_B, 25), tw)
    hy = y + 154
    for ln in head_lines[:3]:
        draw.text((tx, hy), ln, font=font(SERIF_B, 25), fill=INK)
        hy += 30
    cap_lines = wrap(draw, caption, font(SANS, 17), tw)
    cy = hy + 6
    for ln in cap_lines[:5]:
        if cy + 22 > y + ph - 6:
            break
        draw.text((tx, cy), ln, font=font(SANS, 17), fill=GREY)
        cy += 22


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Masthead.
    draw.rectangle([0, 0, W, 148], fill=NAVY)
    centered(draw, "THE WORLD IN ONE DAY", font(SERIF_B, 54), 22, (255, 255, 255))
    centered(draw, "FRIDAY, 4 DECEMBER 2026", font(SANS_B, 26), 96, GOLD)
    draw.line([40, 144, W - 40, 144], fill=GOLD, width=3)

    # Story panels: 2 rows x 3 cols.
    pw, ph, gx, gy = 310, 344, 17, 20
    x0, y0 = 30, 164
    for i, (kicker, headline, caption) in enumerate(STORIES):
        cx = x0 + (i % 3) * (pw + gx)
        cy = y0 + (i // 3) * (ph + gy)
        draw_panel(draw, cx, cy, pw, ph, kicker, headline, caption, ICONS[i])

    # Footer strip.
    draw.rectangle([0, 888, W, H], fill=NAVY)
    draw.line([0, 888, W, 888], fill=GOLD, width=3)
    draw.text((30, 902), "ALSO TODAY:", font=font(SANS_B, 20), fill=GOLD)
    foot_lines = wrap(draw, "  •  ".join(ALSO_TODAY), font(SANS, 19), W - 60)
    fy = 934
    for ln in foot_lines[:2]:
        draw.text((30, fy), ln, font=font(SANS, 19), fill=(235, 235, 235))
        fy += 26
    centered(draw, "4 DECEMBER 2026  •  THE WORLD IN ONE DAY",
             font(SANS, 14), 994, (150, 160, 180))

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG")
    data = open(out, "rb").read()
    print("entry.png:", len(data), "bytes,",
          f"{Image.open(out).size[0]}x{Image.open(out).size[1]}")
    print("sha256:", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()

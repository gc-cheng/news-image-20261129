"""Draw the 29 November 2026 world-news front page (1024x1024 PNG).

Renders the verified story list into a dense newspaper broadsheet in the style
of the bounty’s top entries: masthead, stat strip, region chips, UTC timeline,
three large feature cards with drawn scenes, a grid of medium cards, a world
map with pins, a numbered “also on” list, and a DATE CHECK footer.

Deterministic: same inputs always produce the same bytes (no randomness, no
timestamps, fixed fonts). Run:  python3 build_image.py  (writes entry.png here)
"""

import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024

# ---------------------------------------------------------------- palette ---
PAPER = (247, 242, 228)
PAPER2 = (242, 236, 218)
INK = (26, 26, 26)
NAVY = (18, 38, 77)
NAVY2 = (24, 52, 96)
RED = (164, 31, 31)
RED2 = (139, 26, 26)
GOLD = (201, 162, 39)
GREEN = (30, 125, 50)
AMBER = (180, 83, 9)
TEAL = (14, 116, 144)
GREY = (90, 90, 86)
LIGHT_LINE = (196, 188, 168)
CARD_BG = (255, 253, 246)
MAP_BG = (24, 52, 96)
MAP_LAND = (232, 214, 170)

# ------------------------------------------------------------------ fonts ---
def font(path, size):
    return ImageFont.truetype(path, size)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SERIF_BI = "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_I = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"

F_MAST = lambda s: font(SERIF_B, s)
F_SERIF = lambda s: font(SERIF, s)
F_SERIF_I = lambda s: font(SERIF_I, s)
F_SERIF_BI = lambda s: font(SERIF_BI, s)
F_SANS_B = lambda s: font(SANS_B, s)
F_SANS = lambda s: font(SANS, s)
F_SANS_I = lambda s: font(SANS_I, s)

# ---------------------------------------------------------------- helpers ---
def wrap(text, fnt, width):
    """Split text into lines that fit `width` pixels with font `fnt`."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, x, y, lines, fnt, fill, leading=None):
    """Draw pre-wrapped lines; returns the y after the last line."""
    if leading is None:
        leading = int(fnt.size * 1.18)
    for line in lines:
        d.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def text_center(d, cx, y, text, fnt, fill):
    d.text((cx - fnt.getlength(text) / 2, y), text, font=fnt, fill=fill)


def spaced_text(d, x, y, text, fnt, fill, spacing=2):
    """Draw text with extra letter spacing (for the masthead)."""
    cx = x
    for ch in text:
        d.text((cx, y), ch, font=fnt, fill=fill)
        cx += fnt.getlength(ch) + spacing
    return cx


def badge(d, x, y, label, kind):
    """Status badge; returns its width."""
    colors = {
        "CONFIRMED": (GREEN, (255, 255, 255)),
        "OFFICIAL": (NAVY2, (255, 255, 255)),
        "REPORTED": (AMBER, (255, 255, 255)),
        "CLAIM": (RED, (255, 255, 255)),
    }
    bg, fg = colors[label]
    fnt = F_SANS_B(9)
    w = int(fnt.getlength(label)) + 12
    h = 14
    d.rounded_rectangle([x, y, x + w, y + h], radius=2, fill=bg)
    d.text((x + 6, y + 2), label, font=fnt, fill=fg)
    return w


def chip(d, x, y, label, count, color):
    """Region chip; returns its width."""
    f1, f2 = F_SANS_B(10), F_SANS_B(10)
    tw = f1.getlength(label) + f2.getlength(str(count)) + 16
    w = int(tw)
    d.rounded_rectangle([x, y, x + w, y + 17], radius=3, fill=color)
    d.text((x + 6, y + 3), label, font=f1, fill=(255, 255, 255))
    d.text((x + 8 + f1.getlength(label), y + 3), str(count), font=f2,
           fill=(255, 235, 170))
    return w


# ------------------------------------------------------------------ scenes --
# Flat drawn scenes. Each takes (draw, x, y, w, h) and paints inside the box.
def _sky(d, x, y, w, h, top, bottom):
    d.rectangle([x, y, x + w, y + h], fill=top)
    d.rectangle([x, y + int(h * 0.62), x + w, y + h], fill=bottom)


def s_ballot_spain(d, x, y, w, h):
    _sky(d, x, y, w, h, (223, 232, 242), (214, 196, 160))
    bx, by, bw, bh = x + w * 0.08, y + h * 0.22, w * 0.42, h * 0.55
    d.rectangle([bx, by, bx + bw, by + bh], fill=(250, 246, 235))
    d.polygon([(bx - 4, by), (bx + bw / 2, by - h * 0.16), (bx + bw + 4, by)],
              fill=(164, 31, 31))
    for i in range(4):
        cx = bx + bw * (0.18 + i * 0.22)
        d.rectangle([cx, by + bh * 0.28, cx + bw * 0.07, by + bh * 0.92],
                    fill=(120, 110, 95))
    d.rectangle([bx, by + bh * 0.92, bx + bw, by + bh], fill=(120, 110, 95))
    # ballot box with red/yellow stripes
    kx, ky, kw, kh = x + w * 0.58, y + h * 0.42, w * 0.32, h * 0.42
    d.rectangle([kx, ky, kx + kw, ky + kh], fill=(164, 31, 31))
    d.rectangle([kx, ky + kh * 0.33, kx + kw, ky + kh * 0.66], fill=(252, 196, 0))
    d.rectangle([kx + kw * 0.3, ky - h * 0.14, kx + kw * 0.7, ky], fill=(255, 255, 255))
    d.line([(kx + kw * 0.32, ky - h * 0.1), (kx + kw * 0.45, ky + h * 0.02),
            (kx + kw * 0.72, ky - h * 0.16)], fill=(30, 125, 50), width=3)


def s_tanker(d, x, y, w, h):
    _sky(d, x, y, w, h, (31, 68, 110), (27, 79, 114))
    d.rectangle([x, y + int(h * 0.66), x + w, y + h], fill=(23, 64, 96))
    for i in range(3):
        yy = y + h * (0.72 + i * 0.09)
        d.line([(x + 4, yy), (x + w - 4, yy)], fill=(120, 180, 210), width=2)
    # ship hull
    hx, hy, hw, hh = x + w * 0.12, y + h * 0.42, w * 0.72, h * 0.26
    d.polygon([(hx, hy), (hx + hw, hy), (hx + hw * 0.94, hy + hh),
               (hx + hw * 0.06, hy + hh)], fill=(40, 40, 44))
    d.rectangle([hx + hw * 0.08, hy - h * 0.16, hx + hw * 0.88, hy], fill=(164, 31, 31))
    for i in range(4):
        cx = hx + hw * (0.14 + i * 0.2)
        d.rectangle([cx, hy - h * 0.13, cx + hw * 0.12, hy - h * 0.03],
                    fill=(250, 246, 235))
    # mine + flame
    mx, my = x + w * 0.84, y + h * 0.30
    r = max(4, int(h * 0.09))
    for ang in range(0, 360, 45):
        import math
        a = math.radians(ang)
        d.line([(mx, my), (mx + math.cos(a) * (r + 4), my + math.sin(a) * (r + 4))],
               fill=(20, 20, 20), width=2)
    d.ellipse([mx - r, my - r, mx + r, my + r], fill=(20, 20, 20))
    fx, fy = x + w * 0.30, y + h * 0.30
    d.polygon([(fx, fy - h * 0.16), (fx + w * 0.06, fy), (fx - w * 0.02, fy + h * 0.08),
               (fx + w * 0.10, fy + h * 0.06)], fill=(255, 140, 0))
    d.polygon([(fx + w * 0.03, fy - h * 0.06), (fx + w * 0.07, fy + h * 0.04),
               (fx + w * 0.01, fy + h * 0.10)], fill=(255, 210, 0))


def s_taiwan(d, x, y, w, h):
    _sky(d, x, y, w, h, (214, 232, 222), (190, 205, 175))
    # island shape
    d.polygon([(x + w * 0.30, y + h * 0.15), (x + w * 0.52, y + h * 0.12),
               (x + w * 0.58, y + h * 0.45), (x + w * 0.48, y + h * 0.85),
               (x + w * 0.34, y + h * 0.80), (x + w * 0.26, y + h * 0.45)],
              fill=(46, 125, 70))
    d.ellipse([x + w * 0.60, y + h * 0.55, x + w * 0.78, y + h * 0.85], fill=(30, 125, 50))
    d.line([(x + w * 0.64, y + h * 0.72), (x + w * 0.68, y + h * 0.78),
            (x + w * 0.75, y + h * 0.64)], fill=(255, 255, 255), width=3)
    # ballot box
    kx, ky, kw, kh = x + w * 0.08, y + h * 0.55, w * 0.24, h * 0.32
    d.rectangle([kx, ky, kx + kw, ky + kh], fill=(18, 38, 77))
    d.rectangle([kx, ky + kh * 0.4, kx + kw, ky + kh * 0.6], fill=(255, 255, 255))


def s_drones(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 24, 48))
    for sx, sy in [(0.2, 0.2), (0.55, 0.35), (0.8, 0.18)]:
        px, py = x + w * sx, y + h * sy
        d.ellipse([px - 1, py - 1, px + 1, py + 1], fill=(255, 255, 255))
    for dx, dy, s in [(0.25, 0.45, 0.09), (0.6, 0.55, 0.11), (0.82, 0.4, 0.08)]:
        cx, cy = x + w * dx, y + h * dy
        r = w * s
        d.line([(cx - r, cy), (cx + r, cy)], fill=(200, 200, 200), width=2)
        d.line([(cx, cy - r * 0.5), (cx, cy + r * 0.5)], fill=(200, 200, 200), width=2)
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(255, 140, 0))
    for bx, by in [(0.4, 0.75), (0.7, 0.8)]:
        px, py = x + w * bx, y + h * by
        for ang in range(0, 360, 45):
            import math
            a = math.radians(ang)
            d.line([(px, py), (px + math.cos(a) * 8, py + math.sin(a) * 8)],
                   fill=(255, 190, 0), width=2)


def s_truce(d, x, y, w, h):
    _sky(d, x, y, w, h, (226, 232, 238), (200, 205, 190))
    d.rectangle([x, y + int(h * 0.7), x + w, y + h], fill=(170, 165, 145))
    # dashed front line
    yy = y + h * 0.7
    for i in range(0, int(w), 14):
        d.line([(x + i, yy), (x + i + 8, yy)], fill=(164, 31, 31), width=2)
    # white flag
    px, py = x + w * 0.5, y + h * 0.18
    d.line([(px, py), (px, y + h * 0.72)], fill=(60, 60, 60), width=3)
    d.polygon([(px, py), (px + w * 0.3, py + h * 0.08), (px, py + h * 0.18)],
              fill=(255, 255, 255), outline=(150, 150, 150))
    d.ellipse([x + w * 0.16, y + h * 0.45, x + w * 0.26, y + h * 0.55], fill=(31, 68, 110))
    d.ellipse([x + w * 0.74, y + h * 0.45, x + w * 0.84, y + h * 0.55], fill=(252, 196, 0))


def s_missile(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(20, 34, 66))
    for sx, sy in [(0.15, 0.2), (0.4, 0.12), (0.7, 0.25), (0.88, 0.15)]:
        px, py = x + w * sx, y + h * sy
        d.ellipse([px - 1, py - 1, px + 1, py + 1], fill=(255, 255, 255))
    # dome arc
    d.arc([x - w * 0.3, y + h * 0.55, x + w * 1.3, y + h * 1.9], 180, 360,
          fill=(120, 190, 230), width=3)
    for tx, ty in [(0.3, 0.3), (0.62, 0.22)]:
        px, py = x + w * tx, y + h * ty
        d.line([(px, py + h * 0.35), (px + w * 0.05, py)], fill=(255, 220, 120), width=3)
        d.polygon([(px + w * 0.02, py - h * 0.12), (px + w * 0.08, py - h * 0.02),
                   (px + w * 0.02, py + h * 0.06)], fill=(220, 220, 220))
    d.rectangle([x, y + int(h * 0.85), x + w, y + h], fill=(60, 60, 70))


def s_clinic(d, x, y, w, h):
    _sky(d, x, y, w, h, (232, 228, 218), (205, 198, 180))
    bx, by, bw, bh = x + w * 0.2, y + h * 0.3, w * 0.6, h * 0.55
    d.rectangle([bx, by, bx + bw, by + bh], fill=(250, 246, 235))
    d.rectangle([bx, by, bx + bw, by + h * 0.12], fill=(164, 31, 31))
    d.rectangle([bx + bw * 0.44, by + h * 0.2, bx + bw * 0.56, by + h * 0.42],
                fill=(164, 31, 31))
    d.rectangle([bx + bw * 0.36, by + h * 0.28, bx + bw * 0.64, by + h * 0.36],
                fill=(164, 31, 31))
    for i in range(3):
        wx = bx + bw * (0.14 + i * 0.3)
        d.rectangle([wx, by + bh * 0.62, wx + bw * 0.14, by + bh * 0.88],
                    fill=(120, 140, 170))
    # candle
    cx = x + w * 0.86
    d.rectangle([cx - 2, y + h * 0.55, cx + 2, y + h * 0.85], fill=(255, 255, 255))
    d.polygon([(cx, y + h * 0.42), (cx + 4, y + h * 0.55), (cx - 4, y + h * 0.55)],
              fill=(255, 190, 0))


def s_talks(d, x, y, w, h):
    _sky(d, x, y, w, h, (228, 230, 235), (205, 200, 185))
    # two podiums
    for i, col in enumerate([(18, 38, 77), (120, 30, 30)]):
        px = x + w * (0.18 + i * 0.42)
        d.polygon([(px, y + h * 0.3), (px + w * 0.2, y + h * 0.3),
                   (px + w * 0.16, y + h * 0.9), (px + w * 0.04, y + h * 0.9)],
                  fill=col)
        d.ellipse([px + w * 0.05, y + h * 0.12, px + w * 0.15, y + h * 0.28],
                  fill=(210, 180, 140))
    # broken table line between
    d.line([(x + w * 0.42, y + h * 0.6), (x + w * 0.58, y + h * 0.6)],
           fill=(164, 31, 31), width=3)
    d.line([(x + w * 0.5, y + h * 0.52), (x + w * 0.5, y + h * 0.68)],
           fill=(164, 31, 31), width=3)


def s_swiss(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(164, 31, 31))
    # white cross
    cx, cy = x + w * 0.5, y + h * 0.42
    d.rectangle([cx - w * 0.03, cy - h * 0.2, cx + w * 0.03, cy + h * 0.2],
                fill=(255, 255, 255))
    d.rectangle([cx - w * 0.14, cy - h * 0.06, cx + w * 0.14, cy + h * 0.06],
                fill=(255, 255, 255))
    # fireworks
    import math
    for fx, fy, col in [(0.18, 0.2, (255, 220, 0)), (0.85, 0.25, (255, 255, 255))]:
        px, py = x + w * fx, y + h * fy
        for ang in range(0, 360, 30):
            a = math.radians(ang)
            d.line([(px, py), (px + math.cos(a) * 9, py + math.sin(a) * 9)],
                   fill=col, width=2)
    # ballot box
    kx, ky, kw, kh = x + w * 0.68, y + h * 0.62, w * 0.24, h * 0.28
    d.rectangle([kx, ky, kx + kw, ky + kh], fill=(255, 255, 255))
    d.rectangle([kx, ky + kh * 0.4, kx + kw, ky + kh * 0.6], fill=(164, 31, 31))


def s_pagoda(d, x, y, w, h):
    _sky(d, x, y, w, h, (240, 225, 200), (210, 190, 160))
    cx = x + w * 0.5
    for i in range(3):
        ww = w * (0.5 - i * 0.12)
        yy = y + h * (0.75 - i * 0.2)
        d.polygon([(cx - ww / 2, yy), (cx + ww / 2, yy),
                   (cx + ww * 0.32, yy + h * 0.1), (cx - ww * 0.32, yy + h * 0.1)],
                  fill=(176, 124, 32))
        d.rectangle([cx - ww * 0.3, yy + h * 0.1, cx + ww * 0.3, yy + h * 0.2],
                    fill=(140, 90, 40))
    d.rectangle([cx - 2, y + h * 0.1, cx + 2, y + h * 0.18], fill=(140, 90, 40))
    for sx, sy in [(0.2, 0.25), (0.8, 0.3)]:
        px, py = x + w * sx, y + h * sy
        d.ellipse([px - 8, py - 4, px + 8, py + 4], fill=(120, 120, 120))
        d.ellipse([px - 4, py - 8, px + 10, py + 2], fill=(140, 140, 140))


def s_mine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(90, 75, 55))
    d.rectangle([x, y + int(h * 0.55), x + w, y + h], fill=(60, 50, 38))
    # tunnel arch
    d.pieslice([x + w * 0.25, y + h * 0.2, x + w * 0.75, y + h * 1.1], 180, 360,
               fill=(30, 22, 16))
    d.rectangle([x + w * 0.25, y + h * 0.6, x + w * 0.75, y + h * 0.95], fill=(30, 22, 16))
    # helmet lamp
    hx, hy = x + w * 0.5, y + h * 0.55
    d.arc([hx - 10, hy - 8, hx + 10, hy + 8], 180, 360, fill=(252, 196, 0), width=4)
    d.ellipse([hx - 2, hy - 2, hx + 2, hy + 2], fill=(255, 240, 150))
    d.line([(hx - 14, hy + 14), (hx + 14, hy + 14)], fill=(252, 196, 0), width=2)


def s_virus(d, x, y, w, h):
    _sky(d, x, y, w, h, (235, 225, 215), (215, 205, 190))
    cx, cy = x + w * 0.42, y + h * 0.5
    r = h * 0.26
    import math
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        d.line([(cx + math.cos(a) * r, cy + math.sin(a) * r),
                (cx + math.cos(a) * (r + 7), cy + math.sin(a) * (r + 7))],
               fill=(164, 31, 31), width=3)
        d.ellipse([cx + math.cos(a) * (r + 7) - 2, cy + math.sin(a) * (r + 7) - 2,
                   cx + math.cos(a) * (r + 7) + 2, cy + math.sin(a) * (r + 7) + 2],
                  fill=(164, 31, 31))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(139, 26, 26))
    # medical cross
    kx, ky = x + w * 0.78, y + h * 0.5
    d.rectangle([kx - 3, ky - 12, kx + 3, ky + 12], fill=(30, 125, 50))
    d.rectangle([kx - 12, ky - 3, kx + 12, ky + 3], fill=(30, 125, 50))


def s_quake(d, x, y, w, h):
    _sky(d, x, y, w, h, (225, 228, 235), (200, 200, 195))
    # skyline
    base = y + h * 0.8
    for i, (bw, bh) in enumerate([(0.14, 0.45), (0.1, 0.6), (0.16, 0.35), (0.12, 0.55), (0.14, 0.4)]):
        bx = x + w * (0.06 + i * 0.19)
        d.rectangle([bx, base - h * bh, bx + w * bw, base], fill=(70, 80, 100))
    # crack
    d.line([(x + w * 0.55, y + h * 0.3), (x + w * 0.5, y + h * 0.5),
            (x + w * 0.58, y + h * 0.65), (x + w * 0.52, y + h * 0.85)],
           fill=(164, 31, 31), width=3)
    # seismograph
    d.line([(x + w * 0.05, y + h * 0.12), (x + w * 0.25, y + h * 0.12),
            (x + w * 0.3, y + h * 0.02), (x + w * 0.38, y + h * 0.22),
            (x + w * 0.45, y + h * 0.05), (x + w * 0.6, y + h * 0.12),
            (x + w * 0.95, y + h * 0.12)], fill=(164, 31, 31), width=2)


def s_tennis(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(46, 125, 70))
    d.rectangle([x + w * 0.1, y + h * 0.15, x + w * 0.9, y + h * 0.85],
                fill=(70, 160, 95))
    d.rectangle([x + w * 0.1, y + h * 0.15, x + w * 0.9, y + h * 0.85],
                outline=(255, 255, 255), width=2)
    d.line([(x + w * 0.5, y + h * 0.15), (x + w * 0.5, y + h * 0.85)],
           fill=(255, 255, 255), width=2)
    d.line([(x, y + h * 0.5), (x + w, y + h * 0.5)], fill=(255, 255, 255), width=2)
    # trophy
    tx, ty = x + w * 0.74, y + h * 0.3
    d.polygon([(tx - 8, ty), (tx + 8, ty), (tx + 5, ty + 16), (tx - 5, ty + 16)],
              fill=(201, 162, 39))
    d.ellipse([tx - 12, ty - 4, tx - 4, ty + 6], outline=(201, 162, 39), width=2)
    d.ellipse([tx + 4, ty - 4, tx + 12, ty + 6], outline=(201, 162, 39), width=2)
    d.rectangle([tx - 6, ty + 16, tx + 6, ty + 20], fill=(201, 162, 39))
    # ball
    d.ellipse([x + w * 0.2, y + h * 0.62, x + w * 0.2 + 10, y + h * 0.62 + 10],
              fill=(220, 240, 60))


def s_f1(d, x, y, w, h):
    _sky(d, x, y, w, h, (30, 40, 60), (60, 60, 70))
    d.rectangle([x, y + int(h * 0.62), x + w, y + h], fill=(40, 40, 46))
    for i in range(6):
        d.rectangle([x + i * (w / 6), y + h * 0.62, x + i * (w / 6) + w / 12,
                     y + h * 0.68], fill=(255, 255, 255))
    # race car
    cx, cy = x + w * 0.3, y + h * 0.42
    d.polygon([(cx, cy), (cx + w * 0.4, cy), (cx + w * 0.34, cy + h * 0.12),
               (cx + w * 0.05, cy + h * 0.12)], fill=(164, 31, 31))
    d.rectangle([cx + w * 0.05, cy + h * 0.1, cx + w * 0.38, cy + h * 0.2],
                fill=(120, 20, 20))
    for wx in [0.08, 0.36]:
        d.ellipse([cx + w * wx - 6, cy + h * 0.16, cx + w * wx + 6, cy + h * 0.16 + 12],
                  fill=(15, 15, 15))
    # checkered flag
    fx, fy = x + w * 0.78, y + h * 0.2
    d.line([(fx, fy), (fx, fy + h * 0.5)], fill=(200, 200, 200), width=2)
    for r in range(3):
        for c in range(4):
            if (r + c) % 2 == 0:
                d.rectangle([fx + c * 7, fy + r * 7, fx + c * 7 + 7, fy + r * 7 + 7],
                            fill=(20, 20, 20))


def s_moto(d, x, y, w, h):
    _sky(d, x, y, w, h, (220, 228, 240), (200, 200, 200))
    d.rectangle([x, y + int(h * 0.7), x + w, y + h], fill=(70, 70, 78))
    cx, cy = x + w * 0.5, y + h * 0.5
    r = h * 0.16
    for wx in [cx - w * 0.28, cx + w * 0.28]:
        d.ellipse([wx - r, cy - r, wx + r, cy + r], outline=(20, 20, 20), width=3)
    d.line([(cx - w * 0.28, cy), (cx - w * 0.05, cy - h * 0.22)], fill=(164, 31, 31), width=3)
    d.line([(cx - w * 0.05, cy - h * 0.22), (cx + w * 0.28, cy)], fill=(164, 31, 31), width=3)
    d.line([(cx - w * 0.05, cy - h * 0.22), (cx + w * 0.05, cy - h * 0.3)], fill=(20, 20, 20), width=3)
    for i in range(3):
        d.line([(x + w * 0.05, y + h * (0.3 + i * 0.12)),
                (x + w * 0.2, y + h * (0.3 + i * 0.12))], fill=(150, 150, 150), width=2)


def s_chess(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 230, 210))
    sq = min(w, h) * 0.16
    ox, oy = x + w * 0.08, y + h * 0.12
    for r in range(4):
        for c in range(5):
            if (r + c) % 2 == 0:
                d.rectangle([ox + c * sq, oy + r * sq, ox + (c + 1) * sq,
                             oy + (r + 1) * sq], fill=(60, 45, 30))
    # knight-ish piece
    kx, ky = x + w * 0.72, y + h * 0.3
    d.polygon([(kx, ky - 12), (kx + 10, ky + 2), (kx + 12, ky + 14), (kx - 10, ky + 14),
               (kx - 12, ky + 2)], fill=(30, 30, 30))
    d.rectangle([kx - 12, ky + 14, kx + 12, ky + 18], fill=(30, 30, 30))
    d.ellipse([x + w * 0.7, y + h * 0.62, x + w * 0.7 + 12, y + h * 0.62 + 12],
              fill=(220, 220, 220), outline=(30, 30, 30))


def s_rocket(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(12, 20, 44))
    for sx, sy in [(0.15, 0.2), (0.8, 0.15), (0.6, 0.3), (0.25, 0.5)]:
        px, py = x + w * sx, y + h * sy
        d.ellipse([px - 1, py - 1, px + 1, py + 1], fill=(255, 255, 255))
    cx, cy = x + w * 0.5, y + h * 0.42
    d.polygon([(cx, cy - h * 0.3), (cx + w * 0.07, cy - h * 0.05),
               (cx + w * 0.07, cy + h * 0.15), (cx - w * 0.07, cy + h * 0.15),
               (cx - w * 0.07, cy - h * 0.05)], fill=(230, 230, 230))
    d.polygon([(cx - w * 0.07, cy + h * 0.05), (cx - w * 0.14, cy + h * 0.2),
               (cx - w * 0.07, cy + h * 0.15)], fill=(164, 31, 31))
    d.polygon([(cx + w * 0.07, cy + h * 0.05), (cx + w * 0.14, cy + h * 0.2),
               (cx + w * 0.07, cy + h * 0.15)], fill=(164, 31, 31))
    d.polygon([(cx - w * 0.04, cy + h * 0.15), (cx + w * 0.04, cy + h * 0.15),
               (cx, cy + h * 0.38)], fill=(255, 160, 0))
    d.ellipse([cx - 4, cy - h * 0.12, cx + 4, cy - h * 0.12 + 8], fill=(31, 68, 110))


def s_oil(d, x, y, w, h):
    _sky(d, x, y, w, h, (235, 228, 210), (210, 195, 170))
    # pumpjack
    d.line([(x + w * 0.2, y + h * 0.75), (x + w * 0.32, y + h * 0.25)], fill=(60, 60, 60), width=4)
    d.line([(x + w * 0.32, y + h * 0.25), (x + w * 0.55, y + h * 0.35)], fill=(60, 60, 60), width=4)
    d.line([(x + w * 0.55, y + h * 0.35), (x + w * 0.55, y + h * 0.6)], fill=(60, 60, 60), width=2)
    d.rectangle([x + w * 0.14, y + h * 0.72, x + w * 0.38, y + h * 0.8], fill=(60, 60, 60))
    # barrel
    bx, by, bw, bh = x + w * 0.62, y + h * 0.45, w * 0.26, h * 0.4
    d.rectangle([bx, by, bx + bw, by + bh], fill=(30, 80, 40))
    d.rectangle([bx, by + bh * 0.25, bx + bw, by + bh * 0.32], fill=(20, 60, 30))
    d.rectangle([bx, by + bh * 0.68, bx + bw, by + bh * 0.75], fill=(20, 60, 30))


def s_football(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(46, 125, 70))
    d.rectangle([x + w * 0.1, y + h * 0.2, x + w * 0.9, y + h * 0.85], fill=(70, 160, 95),
                outline=(255, 255, 255), width=2)
    d.line([(x + w * 0.1, y + h * 0.52), (x + w * 0.9, y + h * 0.52)],
           fill=(255, 255, 255), width=2)
    d.ellipse([x + w * 0.44, y + h * 0.42, x + w * 0.56, y + h * 0.62],
              outline=(255, 255, 255), width=2)
    d.ellipse([x + w * 0.2, y + h * 0.62, x + w * 0.2 + 11, y + h * 0.62 + 11],
              fill=(255, 255, 255), outline=(20, 20, 20))


def s_cricket(d, x, y, w, h):
    _sky(d, x, y, w, h, (225, 235, 220), (190, 200, 170))
    d.rectangle([x, y + int(h * 0.7), x + w, y + h], fill=(120, 150, 90))
    # stumps
    sx = x + w * 0.68
    for i in range(3):
        d.line([(sx + i * 5, y + h * 0.45), (sx + i * 5, y + h * 0.72)],
               fill=(220, 190, 120), width=3)
    d.line([(sx, y + h * 0.45), (sx + 10, y + h * 0.45)], fill=(220, 190, 120), width=2)
    # bat
    d.line([(x + w * 0.25, y + h * 0.25), (x + w * 0.4, y + h * 0.6)],
           fill=(200, 160, 100), width=7)
    d.ellipse([x + w * 0.15, y + h * 0.68, x + w * 0.15 + 9, y + h * 0.68 + 9],
              fill=(164, 31, 31))


def s_chart_down(d, x, y, w, h):
    _sky(d, x, y, w, h, (238, 236, 228), (220, 218, 205))
    d.line([(x + w * 0.12, y + h * 0.15), (x + w * 0.12, y + h * 0.85)], fill=(60, 60, 60), width=2)
    d.line([(x + w * 0.12, y + h * 0.85), (x + w * 0.9, y + h * 0.85)], fill=(60, 60, 60), width=2)
    pts = [(0.18, 0.35), (0.35, 0.42), (0.5, 0.38), (0.68, 0.6), (0.85, 0.72)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        d.line([(x + w * ax, y + h * ay), (x + w * bx, y + h * by)],
               fill=(164, 31, 31), width=3)
    ex, ey = x + w * 0.85, y + h * 0.72
    d.polygon([(ex - 8, ey - 2), (ex + 2, ey + 8), (ex + 8, ey - 8)], fill=(164, 31, 31))
    d.text((x + w * 0.16, y + h * 0.2), "-0.2%", font=F_SANS_B(11), fill=(164, 31, 31))


def s_boats(d, x, y, w, h):
    _sky(d, x, y, w, h, (200, 220, 235), (120, 170, 200))
    d.rectangle([x, y + int(h * 0.6), x + w, y + h], fill=(31, 68, 110))
    for i in range(3):
        yy = y + h * (0.66 + i * 0.1)
        d.line([(x + 4, yy), (x + w - 4, yy)], fill=(180, 210, 235), width=2)
    for bx, s in [(0.2, 1.0), (0.6, 0.8)]:
        px = x + w * bx
        d.polygon([(px, y + h * 0.55), (px + w * 0.22 * s, y + h * 0.55),
                   (px + w * 0.18 * s, y + h * 0.68), (px + w * 0.04 * s, y + h * 0.68)],
                  fill=(120, 70, 40))
        d.line([(px + w * 0.11 * s, y + h * 0.55), (px + w * 0.11 * s, y + h * 0.3)],
               fill=(60, 60, 60), width=2)
        d.polygon([(px + w * 0.11 * s, y + h * 0.3), (px + w * 0.11 * s, y + h * 0.52),
                   (px + w * 0.24 * s, y + h * 0.52)], fill=(255, 255, 255))


def s_columns(d, x, y, w, h):
    _sky(d, x, y, w, h, (232, 230, 222), (210, 205, 190))
    bx, by, bw, bh = x + w * 0.15, y + h * 0.25, w * 0.7, h * 0.6
    d.rectangle([bx, by, bx + bw, by + bh], fill=(250, 246, 235))
    d.polygon([(bx - 4, by), (bx + bw / 2, by - h * 0.18), (bx + bw + 4, by)],
              fill=(120, 110, 95))
    for i in range(4):
        cx = bx + bw * (0.14 + i * 0.24)
        d.rectangle([cx, by + bh * 0.15, cx + bw * 0.08, by + bh * 0.9],
                    fill=(120, 110, 95))
    d.rectangle([bx, by + bh * 0.9, bx + bw, by + bh], fill=(120, 110, 95))


def s_vessel(d, x, y, w, h):
    _sky(d, x, y, w, h, (200, 220, 235), (120, 170, 200))
    d.rectangle([x, y + int(h * 0.62), x + w, y + h], fill=(31, 68, 110))
    hx, hy, hw, hh = x + w * 0.15, y + h * 0.45, w * 0.7, h * 0.2
    d.polygon([(hx, hy), (hx + hw, hy), (hx + hw * 0.9, hy + hh),
               (hx + hw * 0.1, hy + hh)], fill=(200, 200, 200))
    d.rectangle([hx + hw * 0.3, hy - h * 0.18, hx + hw * 0.6, hy], fill=(255, 255, 255))
    d.line([(hx + hw * 0.45, hy - h * 0.18), (hx + hw * 0.45, hy - h * 0.34)],
           fill=(60, 60, 60), width=2)
    d.arc([hx + hw * 0.45 - 8, hy - h * 0.4, hx + hw * 0.45 + 8, hy - h * 0.4 + 12],
          0, 360, fill=(164, 31, 31), width=2)
    for i in range(3):
        yy = y + h * (0.68 + i * 0.09)
        d.line([(x + 4, yy), (x + w - 4, yy)], fill=(180, 210, 235), width=2)


def s_satellite(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(12, 20, 44))
    d.ellipse([x + w * 0.05, y + h * 0.1, x + w * 0.95, y + h * 0.9],
              outline=(80, 100, 140), width=2)
    cx, cy = x + w * 0.5, y + h * 0.45
    d.rectangle([cx - w * 0.12, cy - h * 0.1, cx + w * 0.12, cy + h * 0.1],
                fill=(200, 200, 200))
    d.rectangle([cx - w * 0.38, cy - h * 0.06, cx - w * 0.14, cy + h * 0.06],
                fill=(31, 68, 110))
    d.rectangle([cx + w * 0.14, cy - h * 0.06, cx + w * 0.38, cy + h * 0.06],
                fill=(31, 68, 110))
    d.line([(cx - w * 0.14, cy), (cx - w * 0.12, cy)], fill=(150, 150, 150), width=2)
    d.line([(cx + w * 0.12, cy), (cx + w * 0.14, cy)], fill=(150, 150, 150), width=2)
    for sx, sy in [(0.15, 0.2), (0.85, 0.7), (0.2, 0.8)]:
        px, py = x + w * sx, y + h * sy
        d.ellipse([px - 1, py - 1, px + 1, py + 1], fill=(255, 255, 255))


def s_scales(d, x, y, w, h):
    _sky(d, x, y, w, h, (232, 230, 222), (210, 205, 190))
    cx, cy = x + w * 0.5, y + h * 0.45
    d.line([(cx, cy - h * 0.25), (cx, cy + h * 0.3)], fill=(120, 100, 60), width=3)
    d.line([(cx - w * 0.28, cy - h * 0.15), (cx + w * 0.28, cy - h * 0.15)],
           fill=(120, 100, 60), width=3)
    for s in (-1, 1):
        px = cx + s * w * 0.28
        d.line([(px, cy - h * 0.15), (px, cy + h * 0.05)], fill=(120, 100, 60), width=2)
        d.polygon([(px - w * 0.08, cy + h * 0.05), (px + w * 0.08, cy + h * 0.05),
                   (px, cy + h * 0.16)], fill=(176, 124, 32))
    d.rectangle([cx - w * 0.12, cy + h * 0.3, cx + w * 0.12, cy + h * 0.36],
                fill=(120, 100, 60))


def s_landslide(d, x, y, w, h):
    _sky(d, x, y, w, h, (225, 232, 220), (200, 205, 190))
    d.polygon([(x, y + h * 0.8), (x + w * 0.5, y + h * 0.15), (x + w, y + h * 0.8)],
              fill=(110, 140, 80))
    d.polygon([(x + w * 0.35, y + h * 0.4), (x + w * 0.6, y + h * 0.55),
               (x + w * 0.75, y + h * 0.8), (x + w * 0.3, y + h * 0.8)],
              fill=(140, 110, 70))
    for rx, ry, r in [(0.45, 0.55, 5), (0.58, 0.68, 4), (0.5, 0.75, 6)]:
        d.ellipse([x + w * rx - r, y + h * ry - r, x + w * rx + r, y + h * ry + r],
                  fill=(100, 80, 55))
    d.rectangle([x, y + int(h * 0.8), x + w, y + h], fill=(150, 120, 85))


def s_fire(d, x, y, w, h):
    _sky(d, x, y, w, h, (240, 225, 200), (210, 195, 170))
    for tx, th in [(0.15, 0.5), (0.3, 0.65), (0.75, 0.55), (0.88, 0.45)]:
        px = x + w * tx
        d.polygon([(px, y + h * (0.85 - th)), (px + w * 0.05, y + h * 0.85),
                   (px - w * 0.05, y + h * 0.85)], fill=(46, 125, 70))
    cx, cy = x + w * 0.52, y + h * 0.55
    d.polygon([(cx, cy - h * 0.35), (cx + w * 0.1, cy + h * 0.1),
               (cx + w * 0.03, cy + h * 0.28), (cx - w * 0.08, cy + h * 0.28),
               (cx - w * 0.12, cy + h * 0.05)], fill=(255, 140, 0))
    d.polygon([(cx, cy - h * 0.12), (cx + w * 0.05, cy + h * 0.15),
               (cx - w * 0.05, cy + h * 0.2)], fill=(255, 210, 0))
    # helicopter
    hx, hy = x + w * 0.82, y + h * 0.22
    d.ellipse([hx - 8, hy - 4, hx + 8, hy + 4], fill=(164, 31, 31))
    d.line([(hx - 16, hy - 4), (hx + 16, hy - 4)], fill=(60, 60, 60), width=2)


def s_reeds(d, x, y, w, h):
    _sky(d, x, y, w, h, (225, 232, 220), (195, 205, 180))
    d.rectangle([x, y + int(h * 0.72), x + w, y + h], fill=(120, 140, 90))
    for i in range(7):
        rx = x + w * (0.08 + i * 0.13)
        rh = h * (0.3 + (i % 3) * 0.08)
        d.line([(rx, y + h * 0.75), (rx, y + h * 0.75 - rh)], fill=(46, 110, 60), width=3)
        d.ellipse([rx - 2, y + h * 0.75 - rh - 4, rx + 2, y + h * 0.75 - rh + 4],
                  fill=(120, 90, 50))
    cx, cy = x + w * 0.68, y + h * 0.45
    d.polygon([(cx, cy - h * 0.22), (cx + w * 0.07, cy + h * 0.08),
               (cx - w * 0.07, cy + h * 0.12)], fill=(255, 140, 0))
    hx, hy = x + w * 0.2, y + h * 0.2
    d.ellipse([hx - 7, hy - 3, hx + 7, hy + 3], fill=(255, 255, 255))
    d.line([(hx - 14, hy - 3), (hx + 14, hy - 3)], fill=(60, 60, 60), width=2)


def s_seismo(d, x, y, w, h):
    _sky(d, x, y, w, h, (228, 232, 238), (205, 205, 200))
    d.rectangle([x, y + int(h * 0.62), x + w, y + h], fill=(31, 68, 110))
    for i in range(3):
        yy = y + h * (0.68 + i * 0.08)
        d.line([(x + 4, yy), (x + w - 4, yy)], fill=(150, 190, 220), width=2)
    d.line([(x + w * 0.05, y + h * 0.3), (x + w * 0.25, y + h * 0.3),
            (x + w * 0.3, y + h * 0.08), (x + w * 0.38, y + h * 0.5),
            (x + w * 0.45, y + h * 0.15), (x + w * 0.6, y + h * 0.3),
            (x + w * 0.95, y + h * 0.3)], fill=(164, 31, 31), width=3)


def s_paper(d, x, y, w, h):
    _sky(d, x, y, w, h, (238, 236, 228), (220, 218, 205))
    px, py, pw, ph = x + w * 0.2, y + h * 0.15, w * 0.5, h * 0.7
    d.rectangle([px, py, px + pw, py + ph], fill=(255, 255, 255),
                outline=(150, 150, 150))
    for i in range(4):
        yy = py + ph * (0.2 + i * 0.18)
        d.line([(px + pw * 0.12, yy), (px + pw * 0.88, yy)], fill=(120, 120, 120), width=2)
    # pencil
    d.line([(px + pw * 0.85, py + ph * 0.9), (px + pw * 1.05, py + ph * 0.4)],
           fill=(252, 196, 0), width=5)
    d.polygon([(px + pw * 1.02, py + ph * 0.34), (px + pw * 1.1, py + ph * 0.4),
               (px + pw * 1.05, py + ph * 0.48)], fill=(220, 180, 140))


def s_rail(d, x, y, w, h):
    _sky(d, x, y, w, h, (225, 232, 238), (200, 205, 200))
    d.rectangle([x, y + int(h * 0.55), x + w, y + h], fill=(31, 68, 110))
    d.line([(x + w * 0.1, y + h * 0.62), (x + w * 0.9, y + h * 0.62)],
           fill=(200, 200, 200), width=3)
    for i in range(5):
        tx = x + w * (0.15 + i * 0.17)
        d.line([(tx, y + h * 0.58), (tx, y + h * 0.68)], fill=(200, 200, 200), width=2)
    # broken middle
    d.line([(x + w * 0.45, y + h * 0.62), (x + w * 0.55, y + h * 0.78)],
           fill=(200, 200, 200), width=3)
    # bus
    bx, by, bw, bh = x + w * 0.6, y + h * 0.3, w * 0.3, h * 0.18
    d.rectangle([bx, by, bx + bw, by + bh], fill=(252, 196, 0))
    for i in range(3):
        d.rectangle([bx + bw * (0.12 + i * 0.28), by + bh * 0.2,
                     bx + bw * (0.3 + i * 0.28), by + bh * 0.7], fill=(31, 68, 110))


def s_blast(d, x, y, w, h):
    _sky(d, x, y, w, h, (235, 228, 215), (210, 200, 185))
    cx, cy = x + w * 0.5, y + h * 0.42
    import math
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        r = h * (0.2 + (ang % 60) / 60 * 0.12)
        d.line([(cx, cy), (cx + math.cos(a) * r, cy + math.sin(a) * r)],
               fill=(255, 140, 0), width=4)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=(164, 31, 31))
    # vehicle
    vx, vy = x + w * 0.18, y + h * 0.68
    d.rectangle([vx, vy, vx + w * 0.3, vy + h * 0.12], fill=(70, 70, 78))
    d.ellipse([vx + w * 0.05, vy + h * 0.1, vx + w * 0.05 + 8, vy + h * 0.1 + 8],
              fill=(20, 20, 20))
    d.ellipse([vx + w * 0.22, vy + h * 0.1, vx + w * 0.22 + 8, vy + h * 0.1 + 8],
              fill=(20, 20, 20))


def s_vote(d, x, y, w, h):
    _sky(d, x, y, w, h, (228, 234, 240), (205, 205, 195))
    # flag pole
    px = x + w * 0.2
    d.line([(px, y + h * 0.15), (px, y + h * 0.85)], fill=(60, 60, 60), width=3)
    d.rectangle([px, y + h * 0.15, px + w * 0.3, y + h * 0.3], fill=(252, 196, 0))
    d.rectangle([px, y + h * 0.3, px + w * 0.3, y + h * 0.42], fill=(0, 90, 160))
    d.rectangle([px, y + h * 0.42, px + w * 0.3, y + h * 0.55], fill=(164, 31, 31))
    # ballot box
    kx, ky, kw, kh = x + w * 0.58, y + h * 0.45, w * 0.3, h * 0.4
    d.rectangle([kx, ky, kx + kw, ky + kh], fill=(18, 38, 77))
    d.rectangle([kx + kw * 0.3, ky - h * 0.12, kx + kw * 0.7, ky], fill=(255, 255, 255))


def s_plane(d, x, y, w, h):
    _sky(d, x, y, w, h, (200, 220, 240), (220, 228, 238))
    for cx, cy, s in [(0.2, 0.25, 1.0), (0.75, 0.18, 0.8), (0.55, 0.55, 0.9)]:
        px, py = x + w * cx, y + h * cy
        d.ellipse([px - 14 * s, py - 6 * s, px + 14 * s, py + 6 * s],
                  fill=(255, 255, 255))
        d.ellipse([px - 6 * s, py - 10 * s, px + 10 * s, py + 4 * s],
                  fill=(255, 255, 255))
    # plane
    px, py = x + w * 0.5, y + h * 0.55
    d.polygon([(px - w * 0.3, py), (px + w * 0.25, py - h * 0.06),
               (px + w * 0.32, py), (px + w * 0.25, py + h * 0.06)],
              fill=(31, 68, 110))
    d.polygon([(px + w * 0.05, py - h * 0.06), (px + w * 0.12, py - h * 0.22),
               (px + w * 0.18, py - h * 0.06)], fill=(31, 68, 110))
    d.polygon([(px - w * 0.28, py), (px - w * 0.32, py - h * 0.1),
               (px - w * 0.26, py)], fill=(31, 68, 110))


def s_flood(d, x, y, w, h):
    _sky(d, x, y, w, h, (210, 225, 235), (150, 180, 205))
    d.rectangle([x, y + int(h * 0.55), x + w, y + h], fill=(31, 68, 110))
    for i in range(3):
        yy = y + h * (0.62 + i * 0.1)
        d.line([(x + 4, yy), (x + w - 4, yy)], fill=(180, 210, 235), width=2)
    for hx, hw_ in [(0.12, 0.3), (0.55, 0.34)]:
        px = x + w * hx
        d.polygon([(px, y + h * 0.3), (px + w * hw_ / 2, y + h * 0.15),
                   (px + w * hw_, y + h * 0.3)], fill=(139, 26, 26))
        d.rectangle([px, y + h * 0.3, px + w * hw_, y + h * 0.58], fill=(240, 230, 210))
        d.rectangle([px + w * hw_ * 0.4, y + h * 0.42, px + w * hw_ * 0.6,
                     y + h * 0.58], fill=(90, 70, 50))


def s_shield(d, x, y, w, h):
    _sky(d, x, y, w, h, (232, 234, 228), (210, 208, 195))
    cx, cy = x + w * 0.5, y + h * 0.48
    d.polygon([(cx - w * 0.22, cy - h * 0.25), (cx + w * 0.22, cy - h * 0.25),
               (cx + w * 0.22, cy + h * 0.05), (cx, cy + h * 0.32),
               (cx - w * 0.22, cy + h * 0.05)], fill=(30, 125, 50))
    d.line([(cx - w * 0.1, cy), (cx - w * 0.02, cy + h * 0.08),
            (cx + w * 0.12, cy - h * 0.12)], fill=(255, 255, 255), width=3)
    for fx in [0.18, 0.82]:
        px = x + w * fx
        d.ellipse([px - 4, y + h * 0.6, px + 4, y + h * 0.6 + 8], fill=(210, 180, 140))
        d.rectangle([px - 5, y + h * 0.6 + 8, px + 5, y + h * 0.88], fill=(31, 68, 110))


def s_rugby(d, x, y, w, h):
    _sky(d, x, y, w, h, (225, 232, 220), (190, 200, 170))
    d.rectangle([x, y + int(h * 0.65), x + w, y + h], fill=(46, 125, 70))
    # posts
    px = x + w * 0.68
    d.line([(px, y + h * 0.2), (px, y + h * 0.7)], fill=(255, 255, 255), width=3)
    d.line([(px + w * 0.16, y + h * 0.2), (px + w * 0.16, y + h * 0.7)],
           fill=(255, 255, 255), width=3)
    d.line([(px, y + h * 0.62), (px + w * 0.16, y + h * 0.62)], fill=(255, 255, 255), width=3)
    # ball
    bx, by = x + w * 0.3, y + h * 0.5
    d.ellipse([bx - 16, by - 9, bx + 16, by + 9], fill=(139, 26, 26))
    d.line([(bx - 8, by - 4), (bx + 8, by + 4)], fill=(255, 255, 255), width=2)
    d.line([(bx - 8, by + 4), (bx + 8, by - 4)], fill=(255, 255, 255), width=2)


def s_robot(d, x, y, w, h):
    _sky(d, x, y, w, h, (228, 232, 240), (205, 210, 220))
    cx, cy = x + w * 0.5, y + h * 0.5
    d.line([(cx, cy - h * 0.32), (cx, cy - h * 0.18)], fill=(90, 90, 90), width=3)
    d.ellipse([cx - 3, cy - h * 0.38, cx + 3, cy - h * 0.32], fill=(164, 31, 31))
    d.rounded_rectangle([cx - w * 0.2, cy - h * 0.18, cx + w * 0.2, cy + h * 0.22],
                        radius=8, fill=(200, 205, 215))
    d.ellipse([cx - w * 0.1, cy - h * 0.08, cx - w * 0.02, cy + h * 0.02],
              fill=(31, 68, 110))
    d.ellipse([cx + w * 0.02, cy - h * 0.08, cx + w * 0.1, cy + h * 0.02],
              fill=(31, 68, 110))
    d.line([(cx - w * 0.08, cy + h * 0.1), (cx + w * 0.08, cy + h * 0.1)],
           fill=(60, 60, 60), width=2)
    d.rectangle([cx - w * 0.06, cy + h * 0.22, cx + w * 0.06, cy + h * 0.32],
                fill=(150, 155, 165))


SCENES = {
    "ballot_spain": s_ballot_spain, "tanker": s_tanker, "taiwan": s_taiwan,
    "drones": s_drones, "truce": s_truce, "missile": s_missile,
    "clinic": s_clinic, "talks": s_talks, "swiss": s_swiss,
    "pagoda": s_pagoda, "mine": s_mine, "virus": s_virus,
    "quake": s_quake, "tennis": s_tennis, "f1": s_f1, "moto": s_moto,
    "chess": s_chess, "rocket": s_rocket, "oil": s_oil,
    "football": s_football, "cricket": s_cricket, "chart_down": s_chart_down,
    "boats": s_boats, "columns": s_columns, "vessel": s_vessel,
    "satellite": s_satellite, "scales": s_scales, "landslide": s_landslide,
    "fire": s_fire, "reeds": s_reeds, "seismo": s_seismo, "paper": s_paper,
    "rail": s_rail, "blast": s_blast, "vote": s_vote, "plane": s_plane,
    "flood": s_flood, "shield": s_shield, "rugby": s_rugby, "robot": s_robot,
}

# --------------------------------------------------------------------- map --
# Simplified continents in lon/lat, drawn on a dark panel.
CONTINENTS = {
    "N America": [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73),
                  (-60, 60), (-55, 47), (-70, 42), (-80, 32), (-90, 21),
                  (-105, 20), (-115, 30), (-125, 40), (-125, 49), (-145, 60),
                  (-165, 60)],
    "S America": [(-80, 10), (-60, 8), (-50, 0), (-35, -8), (-40, -20),
                  (-50, -30), (-60, -40), (-70, -50), (-75, -30), (-80, -15)],
    "Africa": [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31),
               (35, 28), (43, 12), (51, 11), (48, 0), (40, -10), (35, -20),
               (28, -33), (18, -35), (12, -18), (8, 4), (-8, 5), (-15, 12)],
    "Europe": [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57),
               (12, 55), (18, 56), (21, 60), (25, 65), (30, 70), (40, 68),
               (45, 60), (40, 50), (35, 45), (28, 41), (23, 40), (19, 42),
               (12, 44), (8, 44), (3, 42), (-2, 37)],
    "Asia": [(40, 68), (55, 72), (70, 73), (90, 75), (110, 77), (130, 72),
             (150, 70), (170, 66), (178, 65), (170, 60), (160, 55), (150, 45),
             (140, 40), (130, 35), (127, 33), (122, 30), (120, 22), (110, 10),
             (105, 5), (100, 8), (95, 15), (90, 22), (85, 20), (80, 13),
             (75, 10), (70, 20), (65, 25), (60, 25), (55, 27), (50, 29),
             (48, 30), (45, 40), (42, 45), (40, 55)],
    "Australia": [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32),
                  (135, -35), (140, -38), (147, -39), (150, -37), (153, -27),
                  (150, -22), (146, -19), (142, -11), (136, -12), (132, -12),
                  (126, -14), (122, -17), (118, -20)],
}

# Story number -> (lon, lat) for map pins (stories 1-14).
PINS = {
    1: (-3.7, 40.4), 2: (56.5, 26.5), 3: (121.5, 25.0), 4: (30.5, 50.4),
    5: (33.5, 49.0), 6: (46.7, 24.6), 7: (34.5, 31.5), 8: (35.2, 31.8),
    9: (7.4, 46.9), 10: (97.0, 19.8), 11: (69.2, 29.9), 12: (15.3, -4.3),
    13: (-118.2, 34.0), 14: (11.3, 44.5),
}


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=MAP_BG)
    # graticule
    for gx in range(1, 6):
        xx = x + w * gx / 6
        d.line([(xx, y + 4), (xx, y + h - 4)], fill=(40, 70, 120), width=1)
    for gy in range(1, 4):
        yy = y + h * gy / 4
        d.line([(x + 4, yy), (x + w - 4, yy)], fill=(40, 70, 120), width=1)
    d.text((x + 6, y + 3), "PACIFIC", font=F_SANS(7), fill=(120, 150, 190))
    d.text((x + w - 52, y + 3), "ATLANTIC", font=F_SANS(7), fill=(120, 150, 190))

    def proj(lon, lat):
        px = x + (lon + 180) / 360 * w
        py = y + (75 - lat) / 130 * h
        return (px, py)

    for pts in CONTINENTS.values():
        d.polygon([proj(lon, lat) for lon, lat in pts], fill=MAP_LAND)
    for num, (lon, lat) in PINS.items():
        px, py = proj(lon, lat)
        r = 7
        d.ellipse([px - r, py - r, px + r, py + r], fill=(164, 31, 31),
                  outline=(255, 255, 255), width=1)
        fnt = F_SANS_B(7)
        t = str(num)
        d.text((px - fnt.getlength(t) / 2, py - 4), t, font=fnt,
               fill=(255, 255, 255))


# -------------------------------------------------------------------- data --
# (num, city, field, badge, scene, headline, body, why, source)
FEATURES = [
    (1, "MADRID", "ELECTION", "CONFIRMED", "ballot_spain",
     "PP wins snap election; Vox surge hands the right a majority",
     "PP 134 seats (32.9%), PSOE 116 (28.9%), Vox 52 (16.1%). With UPN's 2, "
     "PP+Vox hold 186 of 350 — a majority. Turnout 79.5%, highest since 1982.",
     "First far-right party in government since Franco if PP+Vox agree a deal.",
     "EL PAIS · REUTERS", "350 SEATS · 176 FOR A MAJORITY"),
    (2, "STRAIT OF HORMUZ", "WAR", "CLAIM", "tanker",
     "Iran claims three more tankers struck mines off Hormuz",
     "IRGC Navy says two tankers hit mines Sunday morning — one a supertanker "
     "with 2M+ barrels north of Khasab — then a third exploded off Ghanam "
     "Island. No ships named, no casualties.",
     "The Strait stayed open; one claim can still move oil prices.",
     "AL JAZEERA · ISNA", "THREE TANKERS — CLAIM"),
    (3, "TAIPEI", "ELECTION", "CONFIRMED", "taiwan",
     "Final count: KMT keeps Taipei, DPP doubles its map",
     "KMT 11 of 22 posts, DPP 10, one independent. Chiang Wan-an holds Taipei, "
     "53.7%. Referendum: YES 7,434,677, NO 4,557,768. Beijing answered Sunday.",
     "Nuclear-free policy ends; DPP's best local night in a decade.",
     "CEC FINAL TALLY · TAIPEI TIMES", "KMT 11 · DPP 10"),
]

# (num, city, field, badge, scene, headline, body, source)
MEDIUM = [
    (4, "KYIV", "WAR", "CONFIRMED", "drones",
     "140 drones in the night barrage",
     "Russia launched 140 drones; Ukraine downed 101. Moscow claims 1,017 downed.",
     "AP · KYIV INDEPENDENT"),
    (5, "KYIV", "DIPLOMACY", "CONFIRMED", "truce",
     "Zelensky offers truce on the front line",
     "Ready to 'stop where we stand' — a 'very big compromise', he tells Al Jazeera.",
     "KYIV INDEPENDENT · AL JAZEERA"),
    (6, "RIYADH", "WAR", "OFFICIAL", "missile",
     "Saudi defences stop three Houthi missiles",
     "One aimed at Riyadh after a 02:30 alert; two more at Al-Ahsa and Abqaiq.",
     "SPA · ARAB NEWS"),
    (7, "GAZA CITY", "WAR", "CONFIRMED", "clinic",
     "UN condemns MSF clinic killings",
     "Two watchmen killed at a marked clinic; UN 'outraged'. MSF toll now 17.",
     "UN NEWS · AP"),
    (8, "JERUSALEM", "POLITICS", "CONFIRMED", "talks",
     "Netanyahu–Eisenkot talks collapse",
     "Two-hour meeting ends in 'significant disagreements' at 14:26. Eisenkot turns to Bennett.",
     "HAARETZ · TIMES OF ISRAEL"),
    (9, "BERN", "REFERENDUM", "OFFICIAL", "swiss",
     "Swiss ease arms exports, ban fireworks",
     "Exports pass 54.3%; fireworks ban 59.8%; pension VAT rise rejected 55.2%.",
     "SWI · BLOOMBERG"),
    (10, "MOE BYE", "WAR", "CONFIRMED", "pagoda",
     "Myanmar toll rises to about 50",
     "Weekend strikes hit a wedding (21 dead) and a market (29 dead). Toll counted Sunday.",
     "AFP · CNA"),
    (11, "KOHLU", "WAR", "CONFIRMED", "mine",
     "Gunmen kill 11 coal miners",
     "Two trucks ambushed in Balochistan; workers abducted, then killed. No claim yet.",
     "REUTERS · DAWN"),
    (12, "KINSHASA", "HEALTH", "CONFIRMED", "virus",
     "Congo Ebola deaths pass 6,000",
     "6,025 dead, 12,254 cases — the country's deadliest outbreak on record.",
     "REUTERS · AL JAZEERA"),
    (13, "LOS ANGELES", "EARTHQUAKE", "CONFIRMED", "quake",
     "Aftershocks pass 100; fresh M3.5",
     "Sunday's M3.5 struck off Hermosa Beach. Saturday's M5.0 rattled the city.",
     "CNN · USGS"),
    (14, "BOLOGNA", "TENNIS", "CONFIRMED", "tennis",
     "Italy beat Spain 2–1, fourth Davis Cup in a row",
     "Musetti wins twice, then takes the doubles 6–2, 7–5 with Vavassori.",
     "ATP TOUR · REUTERS"),
]

# (num, city, text, source) — one line each
ALSO = [
    (15, "LUSAIL", "Antonelli wins Qatar GP by 31.5s from Russell on pole", "F1.com"),
    (16, "VALENCIA", "Fernandez wins final MotoGP; Marquez 2nd in his last race", "MotoGP"),
    (17, "GENEVA", "Sindarov beats Gukesh in Game 5, leads 3–2", "Chess.com"),
    (18, "CAPE CANAVERAL", "Cygnus XL lifts off for the ISS, 11,000 lb aboard", "NASA"),
    (19, "OPEC+", "2027 quota decision put off to June 2027", "Reuters"),
    (20, "LONDON", "Arsenal 2–2 Man City; Arsenal stay six clear", "CNA"),
    (21, "CHRISTCHURCH", "Jurel 88 as India all out for 246; NZ lead by 243", "Cricbuzz"),
    (22, "PARIS", "France slips into technical recession; GDP –0.2% in Q3", "Al Jazeera"),
    (23, "CRETE", "~1,700 migrants rescued or arrived in 48 hours", "Reuters"),
    (24, "LONDON", "No. 10 shelves plan to strip Mandelson of peerage", "BBC"),
    (25, "MANILA", "Philippines accuses China of illegal research in its EEZ", "CNA"),
    (26, "TAIYUAN", "China launches four satellites on Long March-6C", "Xinhua"),
    (27, "MANILA", "Sara Duterte to testify in her own defence on 4 Dec", "GMA"),
    (28, "BANJARNEGARA", "Java landslide kills 5, leaves 2 missing", "BNPB"),
    (29, "GYEONGJU", "Korea wildfire contained in about 7 hours", "Yonhap"),
    (30, "INVERCARGILL", "10 helicopters fight NZ wetland fire, 38 ha", "RNZ"),
    (31, "NAHA", "M5.0 quake off Okinawa; no tsunami warning", "USGS"),
    (32, "BEIJING", "3.45m sit civil service exam for 35,700 posts", "Global Times"),
    (33, "GIA LAI", "Vietnam floods wash out railway; 2,000 bused", "VnExpress"),
    (34, "WEST KORDOFAN", "Sudan drone strikes kill 14 civilians", "Sudan Times"),
    (35, "QUITO", "Ecuador votes in local elections; turnout tops 80%", "CNE"),
    (36, "USA", "Thanksgiving return: TSA to screen 3M+ passengers", "Reuters"),
    (37, "PIURA", "El Nino floods: record 143 mm in 24 hours", "AP"),
    (38, "ABUJA", "Nigeria army: 50 kidnap victims rescued in a week", "Vanguard"),
    (39, "TWICKENHAM", "France beat South Africa 40–34, win Nations title", "Reuters"),
    (40, "SEOUL", "Samsung to unveil first humanoid robot at CES 2027", "Korea Times"),
]

STATS = [
    ("186", "PP+Vox seats; 176 is a majority"),
    ("7,434,677", "yes votes, Taiwan referendum"),
    ("3", "tankers claimed mined off Hormuz"),
    ("6,025", "Ebola deaths, DR Congo"),
    ("3M+", "TSA passengers, busiest US flying day"),
    ("2–1", "Italy beat Spain, 4th Davis Cup"),
]

TIMELINE = [
    ("01:36", "Gyeongju fire"),
    ("02:30", "Riyadh alert"),
    ("03:53", "4 satellites launch"),
    ("08:00", "Spain polls open"),
    ("15:47", "Cygnus lifts off"),
    ("19:00", "Spain polls close"),
]

REGIONS = [
    ("EUROPE", 12, (31, 78, 121)), ("MIDDLE EAST", 5, (139, 26, 26)),
    ("EAST ASIA", 6, (180, 83, 9)), ("SOUTH ASIA", 1, (46, 125, 50)),
    ("SE ASIA", 5, (14, 116, 144)), ("N. AMERICA", 3, (74, 63, 140)),
    ("LATIN AM.", 2, (183, 121, 31)), ("AFRICA", 3, (124, 45, 18)),
    ("OCEANIA", 2, (22, 101, 52)), ("GLOBAL", 1, (71, 85, 105)),
]

DATE_CHECK = (
    "CONFIRMED: official count or several outlets · OFFICIAL: an authority's own word · "
    "REPORTED: one outlet or unnamed sources · CLAIM: one side's word, unverified. "
    "Scenes are drawings, not photographs. Every story happened or was first reported on "
    "Sunday 29 November 2026, or was confirmed on Sunday. Left out as other days' news: "
    "Taiwan voted Sat 28 Nov (final count confirmed Sun) · Victoria voted Sat 28 Nov · "
    "Myanmar strikes Sat 28 Nov (toll Sun) · LA M5.0 quake Sat 28 Nov (aftershocks Sun) · "
    "Gaza MSF killings Fri 27 Nov (UN condemnation Sun) · Macy's parade Sat 28 Nov · "
    "Brentford 4–0 Man Utd Sat 28 Nov · WLFI crash 27–28 Nov · Nvidia pause 26 Nov · "
    "London Museum opened Sat 28 Nov · Kunar school blast Sat 28 Nov · Houthi 4+1 "
    "interceptions Sat 28 Nov · IRGC tanker claim 25 Nov · S&P France outlook Fri 27 Nov · "
    "El Hierro boat 27 Nov · Cairo tanker blast 25–26 Nov · Kenya cult verdict Fri 27 Nov · "
    "Kuwait drone strike Thu 26 Nov · NHK Trophy Sat 28 Nov · Palmeiras 1–0 Estudiantes "
    "Sat 28 Nov · Mexico Pemex announcement Sat 28 Nov."
)

# ------------------------------------------------------------------- layout --
DATE_CHECK_SHORT = (
    "CONFIRMED: official count or several outlets · OFFICIAL: an authority's own word · "
    "REPORTED: one outlet · CLAIM: one side's word, unverified. Scenes are drawings, not "
    "photographs. Every story happened or was first reported on Sunday 29 November 2026, or "
    "was confirmed on Sunday. Left out as other days' news: Taiwan voted Sat 28 Nov (count "
    "confirmed Sun) · Victoria voted Sat 28 Nov · Myanmar strikes Sat 28 Nov (toll Sun) · "
    "LA M5.0 quake Sat 28 Nov (aftershocks Sun) · Gaza MSF killings Fri 27 Nov (UN "
    "condemnation Sun) · Macy's parade Sat 28 Nov · Brentford 4–0 Man Utd Sat 28 Nov · "
    "WLFI crash 27–28 Nov · Nvidia pause 26 Nov · London Museum opened Sat 28 Nov · "
    "Kunar blast Sat 28 Nov · Houthi 4+1 interceptions Sat 28 Nov · IRGC tanker claim "
    "25 Nov · S&P France outlook Fri 27 Nov · El Hierro boat 27 Nov · Cairo tanker blast "
    "25–26 Nov · Kenya cult verdict Fri 27 Nov · Kuwait drone strike Thu 26 Nov · "
    "NHK Trophy Sat 28 Nov · Palmeiras final Sat 28 Nov · Mexico Pemex Sat 28 Nov."
)

X0, X1 = 14, 1010
CW = X1 - X0  # 996


def draw_masthead(d):
    y = 12
    f_top = F_SANS_B(11)
    spaced_text(d, X0, y, "THE WORLD IN ONE DAY", f_top, NAVY, spacing=3)
    right = "40 DATED STORIES · 10 REGIONS · 22 FIELDS · ALL FROM SUNDAY 29 NOVEMBER 2026"
    f_r = F_SANS_B(10)
    d.text((X1 - f_r.getlength(right), y + 1), right, font=f_r, fill=GREY)
    d.line([(X0, 28), (X1, 28)], fill=NAVY, width=2)
    d.text((X0, 30), "Sunday 29 November 2026", font=F_MAST(46), fill=INK)
    sub = ("Spain votes in a snap election · Iran claims three tankers mined off Hormuz · "
           "Taiwan's final count keeps Taipei blue")
    d.text((X0, 78), sub, font=F_SERIF_BI(15), fill=RED2)
    d.line([(X0, 96), (X1, 96)], fill=RED, width=2)


def draw_stats(d):
    y0, y1 = 100, 134
    cell = CW / 6
    f_num, f_lab = F_SANS_B(20), F_SANS(9)
    for i, (num, lab) in enumerate(STATS):
        cx = X0 + cell * i
        text_center(d, cx + cell / 2, y0, num, f_num, RED2)
        for j, line in enumerate(wrap(lab, f_lab, cell - 10)):
            text_center(d, cx + cell / 2, y0 + 22 + j * 11, line, f_lab, GREY)
        if i:
            d.line([(cx, y0 + 2), (cx, y1 - 2)], fill=LIGHT_LINE, width=1)
    d.line([(X0, y1), (X1, y1)], fill=LIGHT_LINE, width=1)


def draw_regions(d):
    y = 138
    x = X0
    for label, count, color in REGIONS:
        x += chip(d, x, y, label, count, color) + 5
    d.line([(X0, 158), (X1, 158)], fill=LIGHT_LINE, width=1)


def draw_timeline(d):
    y0, y1 = 161, 179
    d.rectangle([X0, y0, X1, y1], fill=NAVY)
    f_lab, f_t, f_e = F_SANS_B(10), F_SANS_B(10), F_SANS(10)
    x = X0 + 8
    d.text((x, y0 + 4), "SUNDAY IN UTC", font=f_lab, fill=(255, 220, 120))
    x += f_lab.getlength("SUNDAY IN UTC") + 14
    seg = (X1 - 8 - x) / len(TIMELINE)
    for i, (t, ev) in enumerate(TIMELINE):
        tx = x + seg * i
        d.text((tx, y0 + 4), t, font=f_t, fill=(255, 220, 120))
        d.text((tx + f_t.getlength(t) + 5, y0 + 4), ev, font=f_e,
               fill=(255, 255, 255))


def draw_feature(d, num, city, field, bdg, scene, headline, body, why, src,
                 label, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=(120, 112, 95))
    # scene band
    sh = 88
    SCENES[scene](d, x + 1, y + 1, w - 2, sh - 1)
    d.rectangle([x + 1, y + sh - 18, x + w - 1, y + sh], fill=(20, 20, 20))
    text_center(d, x + w / 2, y + sh - 15, label, F_SANS_B(10), (255, 255, 255))
    # number circle
    r = 12
    d.ellipse([x + 8, y + 8, x + 8 + 2 * r, y + 8 + 2 * r], fill=RED,
              outline=(255, 255, 255), width=2)
    f_n = F_SANS_B(13)
    t = str(num)
    d.text((x + 8 + r - f_n.getlength(t) / 2, y + 8 + 5), t, font=f_n,
           fill=(255, 255, 255))
    # kicker + badge
    ky = y + sh + 6
    d.text((x + 8, ky), f"{city} · {field}", font=F_SANS_B(10), fill=RED2)
    bw = int(F_SANS_B(9).getlength(bdg)) + 12
    badge(d, x + w - 8 - bw, ky - 1, bdg, bdg)
    # headline
    hy = ky + 16
    hl = wrap(headline, F_SANS_B(17), w - 16)
    hy = draw_wrapped(d, x + 8, hy, hl[:2], F_SANS_B(17), INK, leading=18)
    # body
    by = hy + 4
    bl = wrap(body, F_SANS(11), w - 16)
    by = draw_wrapped(d, x + 8, by, bl[:3], F_SANS(11), INK, leading=12)
    # why it matters
    wy = by + 4
    prefix = "WHY IT MATTERS "
    pw = F_SANS_B(10).getlength(prefix)
    d.text((x + 8, wy), "WHY IT MATTERS", font=F_SANS_B(10), fill=RED2)
    wlines = wrap(why, F_SANS(10), w - 16 - pw)
    if wlines:
        d.text((x + 8 + pw, wy), wlines[0], font=F_SANS(10), fill=INK)
    if len(wlines) > 1:
        d.text((x + 8, wy + 11), wlines[1], font=F_SANS(10), fill=INK)
    # source
    d.text((x + 8, y + h - 13), src, font=F_SANS(8), fill=GREY)


def draw_medium(d, num, city, field, bdg, scene, headline, body, src,
                x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=(120, 112, 95))
    sh = 28
    SCENES[scene](d, x + 1, y + 1, w - 2, sh - 1)
    r = 8
    d.ellipse([x + 5, y + 5, x + 5 + 2 * r, y + 5 + 2 * r], fill=RED,
              outline=(255, 255, 255), width=1)
    f_n = F_SANS_B(9)
    t = str(num)
    d.text((x + 5 + r - f_n.getlength(t) / 2, y + 5 + 3), t, font=f_n,
           fill=(255, 255, 255))
    ky = y + sh + 3
    d.text((x + 7, ky), f"{city} · {field}", font=F_SANS_B(9), fill=RED2)
    bw = int(F_SANS_B(9).getlength(bdg)) + 12
    badge(d, x + w - 7 - bw, ky, bdg, bdg)
    hy = ky + 13
    hl = wrap(headline, F_SANS_B(12), w - 14)
    hy = draw_wrapped(d, x + 7, hy, hl[:2], F_SANS_B(12), INK, leading=13)
    by = hy + 1
    bl = wrap(body, F_SANS(9), w - 14)
    draw_wrapped(d, x + 7, by, bl[:2], F_SANS(9), INK, leading=10)
    d.text((x + 7, y + h - 10), src, font=F_SANS(8), fill=GREY)


def draw_also(d):
    y0 = 736
    d.text((X0, y0), "ALSO ON SUNDAY 29 NOVEMBER — 26 MORE DATED STORIES",
           font=F_SANS_B(12), fill=NAVY)
    right = "numbers 15–40 · every item names its source"
    d.text((X1 - F_SANS(9).getlength(right), y0 + 2), right, font=F_SANS(9),
           fill=GREY)
    d.line([(X0, y0 + 18), (X1, y0 + 18)], fill=NAVY, width=1)
    col_w = (CW - 20) / 2
    f_num, f_city, f_txt, f_src = F_SANS_B(10), F_SANS_B(10), F_SANS(10), F_SANS(9)
    for i, (num, city, text, src) in enumerate(ALSO):
        col = i // 13
        row = i % 13
        cx = X0 if col == 0 else X0 + col_w + 20
        yy = y0 + 24 + row * 15
        d.text((cx, yy), str(num), font=f_num, fill=RED2)
        nx = cx + f_num.getlength(str(num)) + 5
        d.text((nx, yy), city, font=f_city, fill=INK)
        tx = nx + f_city.getlength(city) + 5
        d.text((tx, yy), "— " + text, font=f_txt, fill=INK)
        sx = tx + f_txt.getlength("— " + text) + 3
        d.text((sx, yy), f"({src})", font=f_src, fill=GREY)


def draw_date_check(d):
    y0, y1 = 950, 1016
    d.rectangle([X0, y0, X1, y1], fill=(255, 253, 246), outline=RED, width=1)
    d.rectangle([X0, y0, X0 + 92, y1], fill=RED)
    d.text((X0 + 8, y0 + 8), "DATE", font=F_SANS_B(14), fill=(255, 255, 255))
    d.text((X0 + 8, y0 + 24), "CHECK", font=F_SANS_B(14), fill=(255, 255, 255))
    d.text((X0 + 8, y0 + 44), "HOW SURE?", font=F_SANS_B(8), fill=(255, 220, 120))
    lines = wrap(DATE_CHECK_SHORT, F_SANS(9), X1 - (X0 + 100) - 8)
    draw_wrapped(d, X0 + 100, y0 + 5, lines, F_SANS(9), INK, leading=11)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([5, 5, W - 6, H - 6], outline=NAVY, width=2)
    draw_masthead(d)
    draw_stats(d)
    draw_regions(d)
    draw_timeline(d)
    # features
    fw, fh, fy = 326, 228, 180
    for i, feat in enumerate(FEATURES):
        fx = X0 + i * (fw + 9)
        draw_feature(d, *feat, fx, fy, fw, fh)
    # medium grid: rows of 4, 4, then 3 + map
    mw, mh = 243, 104
    rows = [(412, MEDIUM[0:4]), (520, MEDIUM[4:8]), (628, MEDIUM[8:11])]
    for ry, cards in rows:
        for j, card in enumerate(cards):
            cx = X0 + j * (mw + 8)
            draw_medium(d, *card, cx, ry, mw, mh)
    # map in the last slot of row 3
    mx = X0 + 3 * (mw + 8)
    d.rectangle([mx, 628, mx + mw, 628 + mh], fill=CARD_BG,
                outline=(120, 112, 95))
    d.text((mx + 7, 632), "WHERE IT HAPPENED", font=F_SANS_B(10), fill=NAVY)
    d.text((mx + mw - 7 - F_SANS(8).getlength("pins = pictured stories 1–14"),
            633), "pins = pictured stories 1–14", font=F_SANS(8), fill=GREY)
    draw_map(d, mx + 4, 646, mw - 8, mh - 22)
    draw_also(d)
    draw_date_check(d)
    img.save(OUT, format="PNG", optimize=True)
    size = os.path.getsize(OUT)
    sha = hashlib.sha256(open(OUT, "rb").read()).hexdigest()
    print(f"wrote {OUT}: {size} bytes, sha256 {sha}")
    return size, sha


if __name__ == "__main__":
    build()

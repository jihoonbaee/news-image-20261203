#!/usr/bin/env python3
"""Entry for make.fun bounty news-image-20261203.

One 1024x1024 magazine-cover graphic summing up Thursday 3 December 2026.
All artwork is drawn from scratch with PIL primitives (no photos, no logos).
A layout registry records every text bbox so the build can self-check for
clipping and overlap before the PNG is written.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAD = 22

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = FONT_DIR + "DejaVuSerif-Bold.ttf"
SANS_B = FONT_DIR + "DejaVuSans-Bold.ttf"
SANS = FONT_DIR + "DejaVuSans.ttf"

BG = (11, 14, 19)
CARD = (25, 32, 43)
RULE = (44, 53, 67)
TEXT = (246, 241, 232)
MUTED = (154, 165, 180)
GOLD = (233, 181, 74)
RED = (232, 69, 60)
GREEN = (86, 200, 140)

REGIONS = [
    ("EUROPE", (91, 156, 255)),
    ("MIDDLE EAST", (255, 138, 76)),
    ("NORTH AMERICA", (62, 213, 152)),
    ("LATIN AMERICA", (0, 190, 190)),
    ("AFRICA", (242, 193, 78)),
    ("ASIA", (185, 140, 255)),
    ("PACIFIC", (69, 214, 224)),
    ("SPACE", (150, 180, 255)),
    ("CLIMATE", (238, 120, 90)),
    ("FINANCE", (190, 220, 110)),
    ("GLOBAL", (180, 170, 200)),
]
RC = {n: c for n, c in REGIONS}
BAND_COLORS = {
    "EUROPE": RC["EUROPE"],
    "MIDDLE EAST": RC["MIDDLE EAST"],
    "AMERICAS": RC["NORTH AMERICA"],
    "ASIA-PACIFIC": RC["ASIA"],
    "AFRICA": RC["AFRICA"],
    "PLANET & TECH": RC["SPACE"],
}

LOG = []
BOXES = []      # (x0, y0, x1, y1, label)
ERRORS = []
_fc = {}


def font(path, size):
    key = (path, size)
    if key not in _fc:
        _fc[key] = ImageFont.truetype(path, size)
    return _fc[key]


def tw(f, s):
    return f.getlength(s)


def wrap(s, f, maxw):
    out, cur = [], ""
    for word in s.split():
        trial = word if not cur else cur + " " + word
        if tw(f, trial) <= maxw:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def fit_line(s, path, size, minsize, maxw, tag=""):
    for sz in range(size, minsize - 1, -1):
        f = font(path, sz)
        if tw(f, s) <= maxw:
            return f
    ERRORS.append("WIDTH %s: %r needs %.1f > %d at %dpx"
                  % (tag, s, tw(font(path, minsize), s), maxw, minsize))
    return font(path, minsize)


def fit_block(s, path, size, minsize, maxw, maxlines, lh_ratio=1.18, tag=""):
    for sz in range(size, minsize - 1, -1):
        f = font(path, sz)
        lines = wrap(s, f, maxw)
        if len(lines) <= maxlines:
            return f, lines, round(sz * lh_ratio)
    f = font(path, minsize)
    lines = wrap(s, f, maxw)
    ERRORS.append("BLOCK %s: %r wraps to %d > %d at %dpx"
                  % (tag, s, len(lines), maxlines, minsize))
    return f, lines[:maxlines], round(minsize * lh_ratio)


def rr(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def text(d, xy, s, f, fill, anchor="la", panel=None, tag=""):
    if not s:
        return
    d.text(xy, s, font=f, fill=fill, anchor=anchor)
    bb = d.textbbox(xy, s, font=f, anchor=anchor)
    BOXES.append((bb[0], bb[1], bb[2], bb[3], tag or s))
    if panel:
        px0, py0, px1, py1 = panel
        if bb[0] < px0 - 0.6 or bb[2] > px1 + 0.6 or bb[1] < py0 - 0.6 or bb[3] > py1 + 0.6:
            ERRORS.append("CLIP %r bbox=%s panel=%s" % (tag or s, bb, panel))


def spaced(d, xy, s, f, fill, extra=1.4, panel=None):
    x, y = xy
    for ch in s:
        text(d, (x, y), ch, f, fill, panel=panel)
        x += tw(f, ch) + extra


def chip(d, x, y, s, color, panel=None):
    f = font(SANS_B, 8)
    w = tw(f, s) + 9
    h = 12
    rr(d, (x, y, x + w, y + h), 3, outline=color, width=1)
    text(d, (x + 4.5, y + 2), s, f, color, panel=panel)
    return w


# ---------------------------------------------------------------- artwork


def glow(img, pt, color, radius, alpha):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x, y = pt
    for r in range(radius, 0, -2):
        a = int(alpha * (1 - r / radius) ** 2)
        if a > 0:
            d.ellipse((x - r, y - r, x + r, y + r), fill=color + (a,))
    img.alpha_composite(lay)


def art_kyiv(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    for i in range(h):
        t = i / h
        d.line((x, y + i, x + w, y + i),
               fill=(int(8 + 14 * t), int(13 + 13 * t), int(23 + 15 * t)))
    for sx, sy, sz in [(22, 18, 1), (58, 12, 1), (96, 26, 1), (140, 16, 2),
                       (196, 12, 1), (238, 24, 1), (286, 14, 1), (330, 22, 2),
                       (370, 11, 1), (128, 40, 1), (262, 44, 1), (348, 40, 1)]:
        d.ellipse((x + sx, y + sy, x + sx + sz, y + sy + sz), fill=(172, 186, 206))
    d.ellipse((x + w - 56, y + 14, x + w - 34, y + 36), fill=(208, 212, 204))
    d.ellipse((x + w - 56, y + 14, x + w - 44, y + 36), fill=(20, 27, 38))
    base = y + h - 30
    sky = [(0, 58, 26), (24, 82, 20), (42, 66, 30), (70, 96, 22), (90, 74, 26),
           (114, 104, 18), (130, 70, 30), (158, 88, 24), (180, 62, 22),
           (300, 74, 26), (324, 92, 22), (344, 66, 30), (372, 84, 26)]
    for bx, bh, bw in sky:
        d.rectangle((x + bx, base - bh, x + bx + bw, base), fill=(7, 9, 13))
    win = (108, 130, 156)
    for bx, bh, bw in sky:
        cols = max(1, (bw - 8) // 9)
        rows = max(1, (bh - 10) // 17)
        for i in range(cols):
            for j in range(rows):
                if (i * 7 + j * 3 + bx) % 4 != 0:
                    wx = x + bx + 5 + i * 9
                    wy = base - bh + 7 + j * 17
                    d.rectangle((wx, wy, wx + 3, wy + 5), fill=win)
    mx, my, mw = x + 176, base - 48, 116
    d.rectangle((mx, my, mx + mw, base), fill=(16, 13, 15))
    d.rectangle((mx, my, mx + mw, my + 5), fill=(52, 38, 30))
    for i in range(5):
        d.rectangle((mx + 8 + i * 22, my + 30, mx + 22 + i * 22, my + 44),
                    fill=(188, 118, 46) if i % 2 == 0 else (112, 72, 36))
    d.rectangle((mx + 44, my + 16, mx + 72, my + 28), fill=(70, 44, 30))
    glow(img, (mx + 58, my + 4), (255, 138, 52), 78, 70)
    d = ImageDraw.Draw(img)
    for i, fx in enumerate(range(mx + 26, mx + 94, 13)):
        fh = 22 + (i * 5) % 16
        d.polygon([(fx, my + 4), (fx + 6, my + 4 - fh), (fx + 12, my + 4)],
                  fill=(238, 126, 38))
        d.polygon([(fx + 3, my + 4), (fx + 6, my + 4 - fh * 0.58), (fx + 9, my + 4)],
                  fill=(255, 216, 124))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(lay)
    for i in range(10):
        cx = mx + 54 + i * 6 - i * i * 0.35
        cy = my - 12 - i * 13
        r = 11 + i * 3.4
        ds.ellipse((cx - r, cy - r * 0.72, cx + r, cy + r * 0.72),
                   fill=(74, 70, 70, max(0, 44 - i * 3)))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)

    def bez(t):
        p0, p1, p2 = (x + 4, y + 6), (x + 150, y + 26), (mx + 18, my + 2)
        return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])

    for i in range(0, 76, 2):
        a, b = bez(i / 76), bez((i + 1.15) / 76)
        d.line((a[0], a[1], b[0], b[1]), fill=(238, 106, 82), width=2)
    tip = bez(1.0)
    d.polygon([(tip[0] + 1, tip[1] - 4), (tip[0] + 8, tip[1]),
               (tip[0] + 1, tip[1] + 4)], fill=(252, 174, 126))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(lay)
    ds.polygon([(x + 132, base), (x + 186, base - 128), (x + 202, base - 128)],
               fill=(150, 170, 200, 24))
    ds.polygon([(x + 264, base), (x + 276, base - 140), (x + 290, base - 140)],
               fill=(150, 170, 200, 20))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    d.rectangle((x, base, x + w, y + h), fill=(8, 10, 14))
    for i, lx in enumerate(range(x + 20, x + w - 10, 30)):
        c = (232, 60, 52) if i % 2 == 0 else (72, 132, 236)
        d.ellipse((lx - 2, base + 6, lx + 2, base + 11), fill=c)
    d.line((x, base + 1, x + w, base + 1), fill=(44, 50, 60))


def art_atom(img, box, color):
    x, y, w, h = box
    for i in range(3):
        lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lay)
        dl.ellipse((w / 2 - 16, h / 2 - 6, w / 2 + 16, h / 2 + 6),
                   outline=color + (255,), width=2)
        lay = lay.rotate(i * 60, center=(w / 2, h / 2), resample=Image.BICUBIC)
        img.alpha_composite(lay, (int(x), int(y)))
    d = ImageDraw.Draw(img)
    d.ellipse((x + w / 2 - 4, y + h / 2 - 4, x + w / 2 + 4, y + h / 2 + 4),
              fill=(255, 238, 190))
    fy = y + h - 8
    d.rectangle((x + 1, fy - 8, x + 11, fy), fill=(198, 60, 60))
    d.rectangle((x + 5, fy - 8, x + 7, fy), fill=(245, 245, 245))
    d.rectangle((x + 1, fy - 5, x + 11, fy - 3), fill=(245, 245, 245))
    fx = x + w - 12
    for i, c in enumerate([(38, 62, 160), (245, 245, 245), (200, 52, 58)]):
        d.rectangle((fx + i * 4, fy - 8, fx + i * 4 + 4, fy), fill=c)


def art_church(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    bw = 22
    bx = x + w / 2 - bw / 2
    base = y + h - 2
    d.rectangle((bx, y + 14, bx + bw, base), fill=(70, 78, 92))
    d.polygon([(bx - 4, y + 14), (bx + bw / 2, y + 1), (bx + bw + 4, y + 14)],
              fill=(92, 101, 116))
    d.rectangle((bx + bw / 2 - 1, y - 7, bx + bw / 2 + 1, y + 1), fill=(186, 194, 204))
    d.rectangle((bx + bw / 2 - 5, y - 4, bx + bw / 2 + 5, y - 2), fill=(186, 194, 204))
    d.pieslice((bx + 5, base - 15, bx + 17, base), 180, 360, fill=(28, 32, 40))
    d.rectangle((bx + 9, y + 20, bx + 12, y + 26), fill=(198, 166, 98))
    for i, fx in enumerate([x + 4, x + w - 12]):
        fh = 20 + i * 7
        d.polygon([(fx, base), (fx + 4, base - fh), (fx + 8, base)], fill=(238, 122, 54))
        d.polygon([(fx + 2, base), (fx + 4, base - fh * 0.55), (fx + 6, base)],
                  fill=(255, 206, 118))
        for k in range(3):
            d.ellipse((fx + 1 + k, base - fh - 10 - k * 6, fx + 5 + k,
                       base - fh - 4 - k * 6), fill=(88, 84, 80))


def art_tanker(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    sea = y + h - 5
    for yy in range(sea - 2, y + h, 3):
        d.line((x, yy, x + w, yy), fill=(30, 66, 96))
    d.polygon([(x + 3, sea - 8), (x + w - 5, sea - 8), (x + w - 11, sea + 2),
               (x + 9, sea + 2)], fill=(40, 48, 60))
    d.rectangle((x + w - 32, sea - 19, x + w - 19, sea - 8), fill=(60, 70, 84))
    d.rectangle((x + 11, sea - 12, x + 27, sea - 8), fill=(60, 70, 84))
    fx = x + w / 2
    glow(img, (fx, sea - 16), (255, 140, 52), 34, 70)
    d = ImageDraw.Draw(img)
    d.polygon([(fx - 10, sea - 8), (fx, sea - 33), (fx + 10, sea - 8)], fill=(232, 96, 44))
    d.polygon([(fx - 4, sea - 8), (fx + 1, sea - 23), (fx + 6, sea - 8)],
              fill=(255, 208, 108))
    for i in range(4):
        d.ellipse((fx - 7 + i * 3, sea - 44 - i * 8, fx + 2 + i * 3,
                   sea - 37 - i * 8), fill=(76, 74, 74))
    mx, my = x + 17, sea + 4
    d.ellipse((mx - 5, my - 4, mx + 5, my + 3), fill=(92, 100, 112))
    for a in range(0, 360, 45):
        d.line((mx + 5 * math.cos(math.radians(a)), my + 3 * math.sin(math.radians(a)),
                mx + 9 * math.cos(math.radians(a)), my + 6 * math.sin(math.radians(a))),
               fill=(124, 132, 144), width=1)


def art_tents(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    gy = y + h - 14
    d.rectangle((x, gy, x + w, y + h), fill=(28, 62, 90))
    for i in range(5):
        tx = x + 3 + i * 15
        d.polygon([(tx, gy + 2), (tx + 7, gy - 15), (tx + 14, gy + 2)],
                  fill=(198, 192, 178))
        d.polygon([(tx + 5, gy + 2), (tx + 7, gy - 7), (tx + 9, gy + 2)],
                  fill=(58, 56, 56))
    for i, yy in enumerate(range(gy - 2, y + h, 4)):
        off = (i * 7) % 14
        for k in range(0, w, 26):
            d.arc((x + k + off - 9, yy - 3, x + k + off + 9, yy + 3), 200, 340,
                  fill=(100, 160, 202), width=1)
    for i in range(11):
        rx = x + 5 + i * 13
        d.line((rx, y + 2 + (i % 3) * 6, rx - 3, y + 11 + (i % 3) * 6),
               fill=(124, 164, 198))


def art_chart(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    ax0, ay0 = x + 4, y + h - 5
    ax1, ay1 = x + w - 4, y + 5
    d.line((ax0, ay0, ax1, ay0), fill=(72, 82, 96))
    d.line((ax0, ay0, ax0, ay1), fill=(72, 82, 96))
    n = 6
    pts = []
    for i in range(n):
        px = ax0 + (ax1 - ax0) * i / (n - 1)
        py = ay1 + 6 + (ay0 - ay1 - 4) * (i / (n - 1)) ** 1.6
        pts.append((px, py))
    d.line(pts, fill=color, width=2)
    for px, py in pts:
        d.ellipse((px - 1.4, py - 1.4, px + 1.4, py + 1.4), fill=color)


def art_chip(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    s = 24
    cx, cy = x + w / 2, y + h / 2 - 2
    d.rounded_rectangle((cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2), 3,
                        fill=(42, 52, 66), outline=color, width=1)
    d.rectangle((cx - 6, cy - 6, cx + 6, cy + 6), fill=color)
    for i in range(3):
        o = -6 + i * 6
        d.line((cx - s / 2 - 3, cy + o, cx - s / 2, cy + o), fill=color)
        d.line((cx + s / 2, cy + o, cx + s / 2 + 3, cy + o), fill=color)
        d.line((cx + o, cy - s / 2 - 3, cx + o, cy - s / 2), fill=color)
        d.line((cx + o, cy + s / 2, cx + o, cy + s / 2 + 3), fill=color)


def art_parliament(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    cx = x + w / 2
    base = y + h - 4
    d.rectangle((cx - 17, base - 11, cx + 17, base), fill=(54, 62, 76))
    d.pieslice((cx - 12, base - 24, cx + 12, base - 4), 180, 360, fill=(80, 90, 106))
    d.line((cx, base - 24, cx, base - 31), fill=(154, 164, 180), width=2)
    for i in range(9):
        a = math.pi + i * math.pi / 8
        px = cx + 17 * math.cos(a)
        py = base - 2 + 6 * math.sin(a)
        d.ellipse((px - 1.3, py - 1.3, px + 1.3, py + 1.3), fill=color)
    for i in range(5):
        d.line((cx - 16 + i * 8, base - 11, cx - 16 + i * 8, base - 2),
               fill=(40, 48, 60))


def art_gavel(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lay)
    dl.rounded_rectangle((13, 8, 25, 33), 2, fill=(150, 118, 82, 255))
    dl.rounded_rectangle((7, 3, 31, 14), 3, fill=(180, 142, 98, 255))
    dl.rectangle((15, 10, 23, 29), fill=(120, 92, 64, 255))
    lay = lay.rotate(-28, center=(20, 20), resample=Image.BICUBIC)
    img.alpha_composite(lay, (int(x), int(y)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x + 5, y + h - 9, x + 33, y + h - 4), 2, fill=(98, 80, 60))
    for i in range(3):
        d.arc((x + 28 + i * 3, y + 2 + i * 3, x + 38 + i * 3, y + 12 + i * 3),
              300, 60, fill=color)


def art_walk(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    base = y + h - 6
    d.rectangle((x + w - 13, base - 11, x + w - 2, base), fill=(58, 50, 44))
    d.polygon([(x + w - 17, base - 11), (x + w - 7, base - 19), (x + w + 3, base - 11)],
              fill=(78, 66, 56))
    for i in range(3):
        px = x + 7 + i * 11
        hy = base - 21 + (i % 2) * 3
        d.ellipse((px - 2.4, hy - 5, px + 2.4, hy), fill=(216, 198, 170))
        d.line((px, hy, px - 2, hy + 10), fill=(216, 198, 170), width=2)
        d.line((px - 2, hy + 10, px - 5, base), fill=(216, 198, 170), width=2)
        d.line((px - 2, hy + 10, px + 2, base), fill=(216, 198, 170), width=2)
        d.line((px, hy + 2, px + 3, hy + 8), fill=(216, 198, 170), width=2)
    d.line((x + 2, base + 1, x + w - 15, base + 1), fill=(62, 58, 52))


def art_boat(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    sea = y + h - 11
    for i, yy in enumerate(range(sea, y + h, 3)):
        d.arc((x - 3 + (i % 3) * 12, yy - 2, x + 15 + (i % 3) * 12, yy + 4), 200, 340,
              fill=(52, 94, 130), width=1)
        d.arc((x + 17 + (i % 3) * 12, yy - 2, x + 35 + (i % 3) * 12, yy + 4), 200, 340,
              fill=(52, 94, 130), width=1)
    d.polygon([(x + 3, sea - 8), (x + 31, sea - 8), (x + 26, sea + 2), (x + 8, sea + 2)],
              fill=(122, 98, 72))
    d.line((x + 17, sea - 8, x + 17, sea - 19), fill=(162, 142, 112), width=2)
    d.polygon([(x + 18, sea - 19), (x + 29, sea - 10), (x + 18, sea - 10)],
              fill=(192, 172, 132))
    d.ellipse((x + w - 13, sea - 10, x + w - 2, sea + 1), outline=(238, 130, 66), width=2)
    d.ellipse((x + w - 10, sea - 7, x + w - 5, sea - 2), outline=(238, 130, 66), width=1)


def art_thermo(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    cx, cy, r = x + w / 2 + 6, y + h / 2 + 4, 16
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(28, 54, 68), outline=(56, 98, 114))
    for k in (-7, 0, 7):
        d.arc((cx - r, cy - r + k, cx + r, cy + r + k), 205, 335, fill=(216, 96, 58),
              width=1)
    tx = x + 4
    d.rounded_rectangle((tx, y + 2, tx + 7, y + h - 12), 3, outline=(192, 202, 212), width=1)
    d.ellipse((tx - 3, y + h - 16, tx + 10, y + h - 3), outline=(192, 202, 212), width=1)
    d.rectangle((tx + 2, y + 10, tx + 5, y + h - 10), fill=(228, 74, 54))
    d.ellipse((tx - 1, y + h - 14, tx + 8, y + h - 5), fill=(228, 74, 54))
    ly = y + 10
    for i in range(0, w - 14, 5):
        d.line((x + 12 + i, ly, x + min(15 + i, w), ly), fill=(236, 182, 76), width=1)


def art_probe(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    cx, cy = x + w / 2, y + h / 2 + 1
    d.arc((x - 20, y + h - 12, x + 20, y + h + 38), 180, 360, fill=(74, 144, 204), width=2)
    d.arc((x - 20, y + h - 12, x + 20, y + h + 38), 200, 340, fill=(44, 96, 146), width=1)
    d.rectangle((cx - 6, cy - 8, cx + 6, cy + 8), fill=(98, 106, 120))
    d.rectangle((cx - 6, cy - 8, cx + 6, cy - 4), fill=(152, 162, 178))
    for sgn in (-1, 1):
        px = cx + sgn * 8
        d.rectangle((min(px, px + sgn * 15), cy - 6, max(px, px + sgn * 15), cy + 6),
                    fill=(32, 46, 72), outline=(84, 124, 174))
        for k in range(1, 3):
            xx = px + sgn * k * 5
            d.line((xx, cy - 6, xx, cy + 6), fill=(62, 94, 142))
    d.arc((cx - 3, cy - 18, cx + 4, cy - 10), 0, 360, fill=(202, 210, 222))
    d.line((cx, cy - 18, cx - 6, cy - 24), fill=(182, 192, 206))


ART = {
    "kyiv": art_kyiv, "atom": art_atom, "church": art_church, "tanker": art_tanker,
    "tents": art_tents, "chart": art_chart, "chip": art_chip,
    "parliament": art_parliament, "gavel": art_gavel, "walk": art_walk,
    "boat": art_boat, "thermo": art_thermo, "probe": art_probe,
}


def draw_art(img, name, box, color):
    """Render one artwork on its own layer, hard-clipped to box."""
    from PIL import ImageChops
    x, y, w, h = box
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ART[name](layer, box, color)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rectangle((x, y, x + w - 1, y + h - 1), fill=255)
    alpha = ImageChops.multiply(layer.split()[3], mask)
    img.paste(layer, (0, 0), alpha)
    return img


# ---------------------------------------------------------------- data

LEAD = dict(
    title="Kyiv hit for a third day",
    summary=("Russian strike hits the Oasis shopping centre in Obolon, killing 4. "
             "Wednesday's toll rises to 24 as Zelenskyy presses allies for "
             "air-defence interceptors."),
)

BANDS = [
    ("EUROPE", [
        dict(art="atom", title="Nuclear deterrence pact",
             summary="Paris, Copenhagen sign deal", src="REUTERS", chip="CONFIRMED",
             region="EUROPE"),
        dict(art="church", title="Pope decries arson",
             summary="Settler attacks on churches", src="AP", chip="CONFIRMED",
             region="EUROPE"),
    ], [
        ("Germany summons Russia envoy", "EUROPE"),
        ("Russia summons UK and France", "EUROPE"),
        ("EU curbs Russian tourist visas", "EUROPE"),
        ("Norway removes Nobel chair", "EUROPE"),
        ("EU: Meta failed on scam ads", "EUROPE"),
    ]),
    ("MIDDLE EAST", [
        dict(art="tanker", title="Tanker hits a mine",
             summary="Blast and fire off Hormuz", src="REUTERS", chip="CONFIRMED",
             region="MIDDLE EAST"),
        dict(art="tents", title="Gaza tents hit by floods",
             summary="20,000+ tents; children drown", src="AP", chip="REPORTED",
             region="MIDDLE EAST"),
    ], [
        ("Houthi debris hits Riyadh", "MIDDLE EAST"),
        ("Syria navy chief killed", "MIDDLE EAST"),
        ("500 Gaza stabilisation troops", "MIDDLE EAST"),
        ("Israel tests Arrow-4", "MIDDLE EAST"),
        ("Eisenkot: Sunday deadline", "MIDDLE EAST"),
    ]),
    ("AMERICAS", [
        dict(art="chart", title="Jobless claims: 181,000",
             summary="Lowest weekly level since 1969", src="AP", chip="CONFIRMED",
             region="NORTH AMERICA"),
        dict(art="chip", title="Nvidia chips 'smuggled'",
             summary="Huang: he believes so", src="REUTERS", chip="CLAIM",
             region="NORTH AMERICA"),
    ], [
        ("Bitcoin hits two-year low", "FINANCE"),
        ("Court split on weapons bans", "NORTH AMERICA"),
        ("Canada misses 2030 target", "NORTH AMERICA"),
        ("BHP: $8.7bn Argentina copper", "LATIN AMERICA"),
        ("Hasan execution cleared on appeal", "NORTH AMERICA"),
        ("US Treasury cuts UBL over Iran sanctions", "FINANCE"),
    ]),
    ("ASIA-PACIFIC", [
        dict(art="parliament", title="India backs 850 seats",
             summary="Upper house expands lower house", src="AFP", chip="CONFIRMED",
             region="ASIA"),
        dict(art="gavel", title="Ex-first lady jailed 5 yrs",
             summary="South Korea's Kim Keon Hee", src="AFP", chip="CONFIRMED",
             region="ASIA"),
    ], [
        ("Kim Jong Un ends China visit", "ASIA"),
        ("M5.3 quake in Queensland", "PACIFIC"),
        ("37 dead in West Papua", "ASIA"),
        ("Nepal: 3,915 declared dead", "ASIA"),
    ]),
    ("AFRICA", [
        dict(art="walk", title="1,725 flee to Burundi",
             summary="Congo fighting drives them out", src="UN", chip="",
             region="AFRICA"),
        dict(art="boat", title="Mauritania toll: 224",
             summary="Death toll rises to 224", src="AFP", chip="REPORTED",
             region="AFRICA"),
    ], [
        ("Drone hits UN guesthouse", "AFRICA"),
    ]),
    ("PLANET & TECH", [
        dict(art="thermo", title="November breaches 2°C",
             summary="+2.05°C, first month above 2", src="UN", chip="CONFIRMED",
             region="CLIMATE"),
        dict(art="probe", title="Clipper passes Earth",
             summary="Gravity assist at 20:14 UTC", src="AP", chip="",
             region="SPACE"),
    ], [
        ("El Nino strongest since 1950", "CLIMATE"),
        ("Chess: game 8 drawn, 5-3", "GLOBAL"),
        ("Gemini 4 Live: real-time AI", "GLOBAL"),
    ]),
]

def region_counts():
    """Honest per-region tally straight from the story tags."""
    out = {}
    for st in [s for _, cards, _ in BANDS for s in cards]:
        out[st["region"]] = out.get(st["region"], 0) + 1
    for _, _, briefs in BANDS:
        for _, reg in briefs:
            out[reg] = out.get(reg, 0) + 1
    return out


REGION_COUNTS = region_counts()
REGION_COUNT = len([r for r in REGION_COUNTS if REGION_COUNTS[r] > 0])
STORY_COUNT = sum(REGION_COUNTS.values())

NUMBERS = [
    ("4", "killed at the Obolon mall", True),
    ("24", "dead from Kyiv strikes", False),
    ("918", "drones Russia says downed", False),
    ("181K", "US jobless claims, 1969 low", True),
    ("3,915", "declared dead in Nepal", False),
    ("20,000+", "Gaza tents flooded", False),
    ("+2.05°C", "November above pre-industrial", True),
    ("224", "Mauritania boat toll", False),
]

TRAPS = [
    ("Warren Buffett died", "1 Dec"),
    ("Michael Caine died", "1 Dec"),
    ("Estonia closed its border", "1 Dec"),
    ("Mauritania capsize event", "2 Dec"),
]


# ---------------------------------------------------------------- world strip

def draw_world(img, box, counts=None):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    mask = Image.new("L", (w, h), 0)
    dm = ImageDraw.Draw(mask)

    def poly(pts):
        dm.polygon([((lon + 180) / 360 * w, (80 - lat) / 160 * h) for lon, lat in pts],
                   fill=255)

    poly([(-168, 65), (-150, 70), (-125, 70), (-95, 72), (-80, 73), (-60, 60),
          (-55, 50), (-65, 45), (-70, 42), (-75, 35), (-81, 25), (-90, 29),
          (-97, 26), (-105, 20), (-115, 30), (-125, 40), (-130, 55), (-140, 60)])
    poly([(-92, 15), (-83, 8), (-77, 8), (-78, 2), (-81, 0), (-88, 12)])
    poly([(-81, 10), (-75, 11), (-60, 10), (-50, 0), (-35, -5), (-38, -15),
          (-48, -25), (-58, -35), (-62, -40), (-65, -50), (-72, -53),
          (-75, -45), (-72, -30), (-70, -18), (-78, -5)])
    poly([(-17, 15), (-16, 22), (-10, 30), (0, 37), (10, 37), (20, 32), (32, 31),
          (35, 25), (43, 12), (51, 11), (41, -2), (40, -15), (35, -25), (25, -34),
          (18, -34), (12, -18), (8, 4), (-8, 4)])
    poly([(-10, 36), (-9, 44), (-2, 48), (2, 51), (5, 58), (12, 57), (20, 60),
          (30, 60), (30, 45), (28, 41), (22, 37), (15, 38), (12, 45), (3, 43)])
    poly([(30, 60), (60, 70), (100, 75), (140, 72), (160, 68), (170, 60),
          (140, 50), (135, 35), (122, 30), (120, 22), (105, 10), (100, 5),
          (95, 15), (88, 22), (80, 8), (72, 20), (60, 25), (50, 30), (45, 40),
          (35, 42), (30, 45)])
    poly([(113, -22), (115, -35), (130, -32), (140, -38), (150, -35), (153, -25),
          (145, -15), (135, -12), (125, -14)])
    poly([(-45, 60), (-20, 70), (-25, 82), (-50, 82), (-60, 75), (-55, 65)])
    poly([(-8, 50), (2, 51), (0, 58), (-6, 58)])
    poly([(43, -12), (50, -14), (50, -24), (45, -25), (43, -18)])
    poly([(130, 32), (136, 35), (141, 40), (143, 44), (140, 41), (134, 36)])

    # faint filled landmasses, then a brighter dot texture on top
    land = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(land)
    dl.bitmap((int(x), int(y)), mask, fill=(48, 60, 76, 255))
    img.alpha_composite(land)
    for px in range(0, w, 3):
        for py in range(0, h, 3):
            if mask.getpixel((px, py)) > 0:
                d = ImageDraw.Draw(img)
                d.ellipse((x + px, y + py, x + px + 1.4, y + py + 1.4),
                          fill=(74, 88, 108))

    def loc(lon, lat):
        return (x + (lon + 180) / 360 * w, y + (80 - lat) / 160 * h)

    for lon, lat, c in [(12, 50, RC["EUROPE"]),
                        (-100, 40, RC["NORTH AMERICA"]),
                        (-60, -12, RC["LATIN AMERICA"]),
                        (42, 26, RC["MIDDLE EAST"]),
                        (80, 24, RC["ASIA"]),
                        (135, -26, RC["PACIFIC"]),
                        (20, -2, RC["AFRICA"]),
                        (0, 78, RC["SPACE"]),
                        (-30, 8, RC["FINANCE"]),
                        (60, -40, RC["CLIMATE"]),
                        (-150, 0, RC["GLOBAL"])]:
        px, py = loc(lon, lat)
        px = min(max(px, x + 8), x + w - 8)
        py = min(max(py, y + 8), y + h - 8)
        d.ellipse((px - 7, py - 7, px + 7, py + 7), fill=(14, 18, 24), outline=c,
                  width=2)
        d.ellipse((px - 3, py - 3, px + 3, py + 3), fill=c)


# ---------------------------------------------------------------- render

def build():
    img = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(img)

    d.rectangle((0, 0, W, 5), fill=GOLD)
    d.rectangle((0, 5, W, 6), fill=(74, 62, 40))

    f_date = font(SERIF_B, 56)
    text(d, (PAD, 12), "3 DECEMBER 2026", f_date, TEXT)
    d.line((PAD + 1, 74, PAD + 3 + tw(f_date, "3 DECEMBER 2026"), 74), fill=(120, 96, 50))

    f_sub = font(SANS_B, 13)
    spaced(d, (PAD + 2, 82), "THURSDAY · THE WORLD IN ONE DAY", f_sub, (208, 176, 112), 1.5)
    f_sub2 = font(SANS_B, 10)
    spaced(d, (PAD + 2, 101), "36 STORIES · %d REGIONS · 13 ILLUSTRATED" % REGION_COUNT,
           f_sub2, (128, 138, 152), 1.2)

    sx, sy, sd = 898, 16, 80
    d.ellipse((sx, sy, sx + sd, sy + sd), outline=(122, 100, 60), width=1)
    d.ellipse((sx + 6, sy + 6, sx + sd - 6, sy + sd - 6), outline=(72, 62, 44), width=1)
    text(d, (sx + sd / 2, sy + 12), "36", font(SANS_B, 32), GOLD, anchor="ma")
    text(d, (sx + sd / 2, sy + 48), "STORIES", font(SANS_B, 8), (206, 184, 142), anchor="ma")
    text(d, (sx + sd / 2, sy + 59), "%d REGIONS" % REGION_COUNT, font(SANS, 7),
         (150, 142, 122), anchor="ma")

    d.line((PAD, 112, W - PAD, 112), fill=RULE)

    # ---------------- left column
    lx, lw = PAD, 392
    lpanel = (lx, 120, lx + lw, 840)
    draw_art(img, "kyiv", (lx, 120, lw, 184), RED)
    d = ImageDraw.Draw(img)
    d.rectangle((lx, 120, lx + lw, 304), outline=RULE, width=1)
    rr(d, (lx + 8, 126, lx + 96, 140), 3, fill=(18, 12, 14))
    text(d, (lx + 13, 129), "OBOLON, KYIV", font(SANS_B, 8), (252, 196, 156))

    f_lead, lead_lines, llh = fit_block(LEAD["title"], SERIF_B, 34, 30, lw, 2, 1.04, "lead")
    ly = 314
    for ln in lead_lines:
        text(d, (lx, ly), ln, f_lead, TEXT, panel=lpanel)
        ly += llh
    f_sum, sum_lines, slh = fit_block(LEAD["summary"], SANS, 13, 13, lw, 4, 1.24, "leadsum")
    ly += 3
    for ln in sum_lines:
        text(d, (lx, ly), ln, f_sum, (206, 211, 219), panel=lpanel)
        ly += slh
    ly += 7
    chip(d, lx, ly, "CONFIRMED", GREEN, panel=lpanel)
    text(d, (lx + 76, ly + 1), "REUTERS · 3 DEC 2026", font(SANS_B, 8),
         (132, 142, 156), panel=lpanel)
    lead_end = ly + 14

    ny = lead_end + 22
    text(d, (lx, ny), "DAY IN NUMBERS", font(SANS_B, 13), GOLD, panel=lpanel)
    d.line((lx + 124, ny + 8, lx + lw, ny + 8), fill=(82, 68, 44))
    f_num = font(SANS_B, 22)
    f_lab = font(SANS, 10)
    ny += 20
    half = lw // 2
    for i, (num, lab, accent) in enumerate(NUMBERS):
        col = i % 2
        row = i // 2
        cx = lx + col * half
        cy = ny + row * 47
        text(d, (cx, cy), num, f_num, (242, 198, 100) if accent else TEXT, panel=lpanel)
        lab_lines = wrap(lab, f_lab, half - 12)
        if len(lab_lines) > 2:
            ERRORS.append("NUMLABEL %r -> %d lines" % (lab, len(lab_lines)))
        for j, ln in enumerate(lab_lines[:2]):
            text(d, (cx, cy + 25 + j * 11), ln, f_lab, MUTED, panel=lpanel)
    d.line((lx + half - 12, ny + 2, lx + half - 12, ny + 4 * 47 - 12), fill=(44, 50, 60))
    num_end = ny + 4 * 47 - 6

    ty = max(num_end + 14, 692)
    hh = 132
    tpanel = (lx, ty, lx + lw, ty + hh)
    rr(d, tpanel, 4, fill=(24, 17, 19), outline=(112, 50, 46), width=1)
    text(d, (lx + 12, ty + 10), "NOT 3 DECEMBER", font(SANS_B, 12), (238, 122, 112),
         panel=tpanel)
    d.line((lx + 122, ty + 18, lx + lw - 12, ty + 18), fill=(84, 40, 38))
    text(d, (lx + 12, ty + 26), "Old news, wrongly dated - left out",
         font(SANS, 9), (168, 140, 138), panel=tpanel)
    for i, (what, when) in enumerate(TRAPS):
        yy = ty + 46 + i * 22
        d.ellipse((lx + 13, yy + 4, lx + 18, yy + 9), fill=(122, 60, 56))
        text(d, (lx + 25, yy), what, font(SANS, 11), (222, 210, 206), panel=tpanel)
        text(d, (lx + lw - 14, yy), when, font(SANS_B, 11), (238, 132, 120),
             anchor="ra", panel=tpanel)

    # ---------------- right column
    rx, rw = 434, 568
    colw = (rw - 16) // 2
    textw = colw - 52
    rpanel = (rx, 120, rx + rw, 840)
    ry = 120
    counts = {}
    cards_total = 0

    for rname, cards, briefs in BANDS:
        col = BAND_COLORS[rname]
        n = len(cards) + len(briefs)
        counts[rname] = n
        cards_total += len(cards)

        f_rh = font(SANS_B, 11)
        spaced(d, (rx, ry), rname, f_rh, col, 1.6, panel=rpanel)
        hw = tw(f_rh, rname) + len(rname) * 1.6
        d.line((rx + hw + 8, ry + 7, rx + rw - 24, ry + 7), fill=(46, 54, 66))
        text(d, (rx + rw, ry - 1), str(n), font(SANS_B, 11), col, anchor="ra",
             panel=rpanel)
        ry += 16

        CARD_H = 52
        for i, st in enumerate(cards):
            cx = rx + (i % 2) * (colw + 16)
            cy = ry + (i // 2) * (CARD_H + 4)
            cpanel = (cx, cy, cx + colw, cy + CARD_H)
            d.rounded_rectangle(cpanel, 4, fill=CARD, outline=(38, 46, 58), width=1)
            d.rectangle((cx, cy + 8, cx + 3, cy + CARD_H - 8), fill=col)
            draw_art(img, st["art"], (cx + 8, cy + 9, 32, 32), col)
            d = ImageDraw.Draw(img)
            tx = cx + 48
            f_h = fit_line(st["title"], SANS_B, 16, 14, textw, "head " + st["title"])
            text(d, (tx, cy + 3), st["title"], f_h, TEXT, panel=cpanel)
            f_s = fit_line(st["summary"], SANS, 13, 12, textw, "sum " + st["summary"])
            text(d, (tx, cy + 21), st["summary"], f_s, (180, 190, 204), panel=cpanel)
            f_src = font(SANS_B, 8)
            text(d, (tx, cy + 39), st["src"], f_src, (122, 134, 150), panel=cpanel)
            if st["chip"]:
                chip(d, tx + tw(f_src, st["src"]) + 6, cy + 38, st["chip"],
                     GREEN if st["chip"] == "CONFIRMED" else (232, 162, 84),
                     panel=cpanel)
        rows = (len(cards) + 1) // 2
        ry += rows * (CARD_H + 4)

        f_b = font(SANS_B, 14)
        ROW_H = 15

        rows = []
        cur, curw = [], 0.0
        for b, reg in briefs:
            bw = tw(f_b, b) + 14
            if bw > colw:
                if cur:
                    rows.append(("half", cur))
                    cur, curw = [], 0.0
                rows.append(("full", [(b, reg)]))
            else:
                if cur and curw + bw > rw:
                    rows.append(("half", cur))
                    cur, curw = [], 0.0
                cur.append((b, reg))
                curw += bw
        if cur:
            rows.append(("half", cur))

        for kind, items in rows:
            for i, (b, reg) in enumerate(items):
                if kind == "full":
                    bx = rx
                else:
                    bx = rx + i * (colw + 16)
                by = ry
                d.ellipse((bx + 1, by + 5, bx + 6, by + 10), fill=RC[reg])
                text(d, (bx + 10, by), b, f_b, (216, 221, 229), panel=rpanel)
                if tw(f_b, b) > (rw if kind == "full" else colw) - 10:
                    ERRORS.append("BRIEF %r width %.1f overflow" % (b, tw(f_b, b)))
            ry += ROW_H
        ry += 7

    right_end = ry

    # ---------------- world strip
    wy = 846
    d.line((PAD, wy - 8, W - PAD, wy - 8), fill=(42, 50, 60))
    draw_world(img, (PAD, wy, W - 2 * PAD, 46))
    d = ImageDraw.Draw(img)
    text(d, (PAD, wy + 50), "REGIONS", font(SANS_B, 8), (110, 122, 136))
    f_lg = font(SANS_B, 10)
    GAP = 10
    rows, cur, curw = [], [], 0.0
    for rname, col in REGIONS:
        label = "%s %d" % (rname, REGION_COUNTS.get(rname, 0))
        lw = tw(f_lg, label) + 11
        if cur and curw + lw + GAP > W - 2 * PAD:
            rows.append(cur)
            cur, curw = [], 0.0
        cur.append((rname, label, col, lw))
        curw += lw + GAP
    if cur:
        rows.append(cur)
    for ri, row in enumerate(rows):
        lx2 = PAD
        ly2 = wy + 60 + ri * 13
        for rname, label, col, lw in row:
            d.rounded_rectangle((lx2, ly2 + 2, lx2 + 7, ly2 + 9), 1, fill=col)
            text(d, (lx2 + 11, ly2), label, f_lg, (216, 222, 231))
            lx2 += lw + GAP
        if lx2 > W - PAD:
            ERRORS.append("LEGEND overflow %.1f" % (lx2 - (W - PAD)))

    # ---------------- footer
    d.line((PAD, 952, W - PAD, 952), fill=(42, 50, 60))
    text(d, (PAD, 962),
         "Every event reported Thursday 3 December 2026 - Reuters, AP, AFP, UN agencies",
         font(SANS, 10), (152, 162, 176))
    text(d, (W - PAD, 962), "%d REGIONS · news-image-20261203" % REGION_COUNT,
         font(SANS, 9), (98, 106, 118), anchor="ra")
    d.rectangle((0, H - 4, W, H), fill=(58, 48, 32))

    LOG.append("bands_end=%d world=%d total=%d cards=%d counts=%s"
               % (right_end, wy, sum(counts.values()), cards_total, counts))
    return img.convert("RGB")


def verify():
    for b in BOXES:
        if b[0] < 1 or b[1] < 1 or b[2] > W - 1 or b[3] > H - 1:
            ERRORS.append("OUT OF CANVAS %r %s" % (b[4], b[:4]))
    for i in range(len(BOXES)):
        a = BOXES[i]
        for j in range(i + 1, len(BOXES)):
            b = BOXES[j]
            ox = min(a[2], b[2]) - max(a[0], b[0])
            oy = min(a[3], b[3]) - max(a[1], b[1])
            if ox > 1.0 and oy > 1.0:
                ERRORS.append("OVERLAP %r / %r (%.1fx%.1f)" % (a[4], b[4], ox, oy))


def main():
    img = build()
    verify()
    assert img.size == (W, H)
    outdir = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(outdir, "entry.png")
    img.save(out, optimize=True)
    img.resize((300, 300), Image.LANCZOS).save(os.path.join(outdir, "entry-300.png"))
    print("saved", out, os.path.getsize(out), "bytes")
    for e in LOG:
        print("INFO", e)
    real = [e for e in ERRORS]
    for e in real:
        print("ERR", e)
    print("ERRORS", len(real))


if __name__ == "__main__":
    main()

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
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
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
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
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
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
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


def _sky(d, box, top, bot):
    x, y, w, h = box
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.line((x, y + i, x + w - 1, y + i), fill=c)


def art_atom(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    _sky(d, box, (20, 26, 42), (9, 12, 19))
    gy = y + h - 18
    d.rectangle((x, gy, x + w - 1, y + h - 1), fill=(12, 17, 25))
    d.line((x, gy, x + w - 1, gy), fill=(44, 56, 74))
    cx, cy = x + w / 2, gy - 36
    lcx, lcy = cx - x, cy - y
    for ang in (0, 60, 120):
        lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lay)
        dl.ellipse((lcx - 38, lcy - 13, lcx + 38, lcy + 13),
                   outline=color + (230,), width=2)
        lay = lay.rotate(ang, center=(lcx, lcy), resample=Image.BICUBIC)
        img.alpha_composite(lay, (int(x), int(y)))
    d = ImageDraw.Draw(img)
    d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=(255, 238, 190))
    d.ellipse((cx - 2, cy - 2, cx + 2, cy + 2), fill=(255, 255, 255))
    for i, fx in enumerate((x + 10, x + w - 22)):
        d.line((fx, gy, fx, gy - 22), fill=(158, 168, 184), width=2)
        d.rectangle((fx + 1, gy - 22, fx + 13, gy - 14),
                    fill=(58, 96, 180) if i == 0 else (206, 64, 64))
        d.rectangle((fx + 5, gy - 22, fx + 7, gy - 14), fill=(240, 240, 240))
    for k in range(6):
        d.ellipse((x + 14 + k * 16, gy + 5, x + 18 + k * 16, gy + 9),
                  fill=(40, 54, 72))


def art_church(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    _sky(d, box, (30, 22, 28), (12, 11, 16))
    gy = y + h - 16
    d.rectangle((x, gy, x + w - 1, y + h - 1), fill=(14, 12, 14))
    cx = x + w / 2
    base = gy
    d.rectangle((cx - 22, base - 38, cx + 22, base), fill=(64, 60, 70))
    d.polygon([(cx - 26, base - 38), (cx, base - 56), (cx + 26, base - 38)],
              fill=(88, 84, 96))
    d.line((cx, base - 56, cx, base - 70), fill=(196, 204, 214), width=2)
    d.line((cx - 6, base - 66, cx + 6, base - 66), fill=(196, 204, 214), width=2)
    d.pieslice((cx - 8, base - 22, cx + 8, base - 2), 180, 360, fill=(26, 22, 28))
    d.rectangle((cx - 8, base - 12, cx + 8, base), fill=(26, 22, 28))
    for wx in (cx - 16, cx + 10):
        d.rectangle((wx, base - 30, wx + 6, base - 22), fill=(198, 166, 98))
    for i, fx in enumerate((x + 8, x + w - 18)):
        fh = 16 + i * 5
        d.polygon([(fx, base), (fx + 5, base - fh), (fx + 10, base)],
                  fill=(236, 120, 48))
        d.polygon([(fx + 2, base), (fx + 5, base - fh * 0.6), (fx + 8, base)],
                  fill=(255, 212, 120))
    for i in range(4):
        d.ellipse((cx - 6 + i * 3, base - 64 - i * 7, cx + 2 + i * 3,
                   base - 58 - i * 7), fill=(78, 74, 74))


def art_tanker(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    _sky(d, box, (34, 22, 26), (12, 14, 20))
    sea = y + h - 34
    d.rectangle((x, sea, x + w - 1, y + h - 1), fill=(18, 42, 64))
    for yy in range(sea + 4, y + h, 4):
        d.line((x, yy, x + w - 1, yy), fill=(26, 58, 84))
    d.polygon([(x + 6, sea - 2), (x + w - 8, sea - 2), (x + w - 16, sea + 6),
               (x + 14, sea + 6)], fill=(44, 50, 62))
    d.rectangle((x + w - 34, sea - 14, x + w - 22, sea - 2), fill=(64, 74, 88))
    d.rectangle((x + 14, sea - 10, x + 30, sea - 2), fill=(64, 74, 88))
    fx = x + w / 2
    glow(img, (fx, sea - 12), (255, 140, 52), 30, 80)
    d = ImageDraw.Draw(img)
    d.polygon([(fx - 9, sea - 2), (fx, sea - 26), (fx + 9, sea - 2)],
              fill=(234, 98, 44))
    d.polygon([(fx - 3, sea - 2), (fx + 1, sea - 18), (fx + 5, sea - 2)],
              fill=(255, 212, 110))
    for i in range(4):
        d.ellipse((fx - 6 + i * 3, sea - 34 - i * 8, fx + 2 + i * 3,
                   sea - 27 - i * 8), fill=(78, 76, 76))
    mx, my = x + 18, sea + 10
    d.ellipse((mx - 6, my - 5, mx + 6, my + 5), fill=(74, 82, 96))
    for a in range(0, 360, 45):
        d.line((mx + 6 * math.cos(math.radians(a)),
                my + 4 * math.sin(math.radians(a)),
                mx + 10 * math.cos(math.radians(a)),
                my + 7 * math.sin(math.radians(a))), fill=(120, 128, 142))
    for i in range(3):
        d.arc((x + 30 + i * 22, sea + 2, x + 52 + i * 22, sea + 10),
              200, 340, fill=(52, 94, 130))


def art_tents(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    _sky(d, box, (26, 30, 42), (12, 16, 24))
    for cxx, cyy in [(x + 20, y + 16), (x + 62, y + 10), (x + 92, y + 20)]:
        d.ellipse((cxx - 14, cyy - 6, cxx + 14, cyy + 8), fill=(46, 54, 70))
    for i in range(14):
        rx = x + 4 + (i * 8) % 100
        ry = y + 22 + (i * 11) % 40
        d.line((rx, ry, rx - 2, ry + 7), fill=(86, 112, 146))
    gy = y + h - 22
    d.rectangle((x, gy, x + w - 1, y + h - 1), fill=(24, 52, 78))
    for i in range(3):
        d.arc((x + 4 + i * 26, gy - 2, x + 30 + i * 26, gy + 8),
              200, 340, fill=(72, 124, 168))
    for i, tx in enumerate((x + 10, x + 44, x + 78)):
        d.polygon([(tx, gy - 2), (tx + 13, gy - 24), (tx + 26, gy - 2)],
                  fill=(204, 198, 184))
        d.polygon([(tx + 9, gy - 2), (tx + 13, gy - 13), (tx + 17, gy - 2)],
                  fill=(56, 54, 54))
        d.line((tx, gy - 2, tx + 13, gy - 24), fill=(228, 222, 208))
    for i in range(4):
        d.line((x + 8 + i * 24, gy + 8, x + 26 + i * 24, gy + 8),
               fill=(40, 74, 104))


def art_chart(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    _sky(d, box, (16, 22, 30), (12, 16, 22))
    ax0, ay0 = x + 8, y + h - 12
    ax1, ay1 = x + w - 8, y + 10
    for i in range(1, 4):
        yy = ay0 - (ay0 - ay1) * i / 4
        d.line((ax0, yy, ax1, yy), fill=(30, 40, 52))
    d.line((ax0, ay0, ax1, ay0), fill=(70, 82, 98))
    d.line((ax0, ay0, ax0, ay1), fill=(70, 82, 98))
    vals = [0.85, 0.72, 0.60, 0.48, 0.36, 0.22]
    pts = []
    for i, v in enumerate(vals):
        px = ax0 + (ax1 - ax0) * i / (len(vals) - 1)
        py = ay0 - (ay0 - ay1 - 4) * v
        pts.append((px, py))
    d.line(pts, fill=color, width=2)
    for px, py in pts:
        d.ellipse((px - 2, py - 2, px + 2, py + 2), fill=color)
    d.polygon([(ax1 - 2, pts[-1][1] - 2), (ax1 + 4, pts[-1][1] + 6),
               (ax1 - 8, pts[-1][1] + 6)], fill=(236, 120, 90))


def art_chip(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    _sky(d, box, (16, 24, 30), (11, 16, 22))
    cx, cy = x + w / 2, y + h / 2 - 2
    s = 44
    for i in range(4):
        o = -18 + i * 12
        d.line((cx - s / 2 - 14, cy + o, cx - s / 2, cy + o), fill=(48, 70, 88))
        d.line((cx + s / 2, cy + o, cx + s / 2 + 14, cy + o), fill=(48, 70, 88))
        d.line((cx + o, cy - s / 2 - 14, cx + o, cy - s / 2), fill=(48, 70, 88))
        d.line((cx + o, cy + s / 2, cx + o, cy + s / 2 + 14), fill=(48, 70, 88))
    d.rounded_rectangle((cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2), 4,
                        fill=(40, 50, 64), outline=color, width=2)
    d.rectangle((cx - 12, cy - 12, cx + 12, cy + 12), fill=color)
    d.line((cx - 12, cy, cx + 12, cy), fill=(16, 24, 30))
    d.line((cx, cy - 12, cx, cy + 12), fill=(16, 24, 30))
    for i in range(5):
        o = -16 + i * 8
        d.line((cx - s / 2 - 6, cy + o, cx - s / 2, cy + o), fill=color, width=2)
        d.line((cx + s / 2, cy + o, cx + s / 2 + 6, cy + o), fill=color, width=2)
        d.line((cx + o, cy - s / 2 - 6, cx + o, cy - s / 2), fill=color, width=2)
        d.line((cx + o, cy + s / 2, cx + o, cy + s / 2 + 6), fill=color, width=2)


def art_parliament(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    _sky(d, box, (24, 26, 36), (12, 14, 20))
    base = y + h - 14
    d.rectangle((x, base, x + w - 1, y + h - 1), fill=(20, 26, 34))
    cx = x + w / 2
    for i in range(3):
        d.rectangle((cx - 30 + i * 2, base - 4 + i * 4, cx + 30 - i * 2,
                     base + i * 4), fill=(52, 58, 70))
    d.rectangle((cx - 26, base - 30, cx + 26, base - 6), fill=(64, 70, 84))
    for i in range(7):
        px = cx - 24 + i * 8
        d.line((px, base - 28, px, base - 8), fill=(40, 46, 58), width=2)
    d.pieslice((cx - 20, base - 52, cx + 20, base - 14), 180, 360, fill=(82, 90, 106))
    d.line((cx, base - 52, cx, base - 62), fill=(170, 180, 196), width=2)
    d.rectangle((cx - 4, base - 62, cx + 5, base - 58), fill=(198, 166, 98))
    for i in range(5):
        d.ellipse((cx - 18 + i * 8, base - 20, cx - 15 + i * 8, base - 17),
                  fill=color)


def art_gavel(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    _sky(d, box, (24, 22, 26), (12, 11, 14))
    for i in range(5):
        bx = x + 14 + i * 20
        d.line((bx, y + 8, bx, y + h - 16), fill=(58, 64, 76), width=3)
    d.line((x + 8, y + 14, x + w - 8, y + 14), fill=(58, 64, 76), width=3)
    d.rounded_rectangle((x + 22, y + h - 24, x + 82, y + h - 14), 3,
                        fill=(96, 78, 58))
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lay)
    dl.rounded_rectangle((w / 2 - 6, h / 2 - 14, w / 2 + 6, h / 2 + 16), 2,
                         fill=(150, 118, 82, 255))
    dl.rounded_rectangle((w / 2 - 14, h / 2 - 20, w / 2 + 14, h / 2 - 6), 3,
                         fill=(180, 142, 98, 255))
    lay = lay.rotate(-28, center=(w / 2, h / 2), resample=Image.BICUBIC)
    img.alpha_composite(lay, (int(x), int(y)))
    d = ImageDraw.Draw(img)
    for i in range(3):
        d.arc((x + 66 + i * 4, y + 10 + i * 4, x + 80 + i * 4, y + 24 + i * 4),
              300, 60, fill=color)


def art_walk(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    _sky(d, box, (26, 30, 40), (14, 16, 22))
    d.polygon([(x, y + h - 30), (x + 40, y + h - 52), (x + 80, y + h - 34),
               (x + w, y + h - 50), (x + w, y + h), (x, y + h)],
              fill=(24, 32, 42))
    base = y + h - 18
    d.rectangle((x, base, x + w - 1, y + h - 1), fill=(30, 26, 22))
    d.polygon([(x + 10, base), (x + 40, base - 14), (x + 70, base - 14),
               (x + w - 6, base)], fill=(60, 52, 42))
    for i in range(4):
        px = x + 16 + i * 18
        hy = base - 30 + (i % 2) * 2
        d.ellipse((px - 3, hy - 6, px + 3, hy), fill=(214, 196, 168))
        d.line((px, hy, px - 2, hy + 11), fill=(214, 196, 168), width=3)
        d.line((px - 2, hy + 11, px - 5, base), fill=(214, 196, 168), width=3)
        d.line((px - 2, hy + 11, px + 3, base), fill=(214, 196, 168), width=3)
        d.line((px, hy + 2, px + 5, hy + 8), fill=(214, 196, 168), width=2)
        d.ellipse((px + 3, hy + 2, px + 9, hy + 8), fill=(150, 120, 88))
    d.ellipse((x + w - 20, y + 10, x + w - 6, y + 24), fill=(236, 196, 120))


def art_boat(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    _sky(d, box, (22, 28, 44), (12, 16, 26))
    sea = y + h - 28
    d.rectangle((x, sea, x + w - 1, y + h - 1), fill=(18, 46, 70))
    for i in range(4):
        d.arc((x + 2 + i * 24, sea - 2, x + 26 + i * 24, sea + 8),
              200, 340, fill=(40, 82, 118))
    d.ellipse((x + w - 22, y + 10, x + w - 8, y + 24), fill=(226, 228, 210))
    d.ellipse((x + w - 22, y + 10, x + w - 14, y + 24), fill=(16, 20, 32))
    d.polygon([(x + 10, sea - 4), (x + 58, sea - 4), (x + 50, sea + 4),
               (x + 18, sea + 4)], fill=(122, 96, 68))
    d.line((x + 34, sea - 4, x + 34, sea - 28), fill=(162, 142, 112), width=2)
    d.polygon([(x + 35, sea - 28), (x + 54, sea - 8), (x + 35, sea - 8)],
              fill=(198, 178, 138))
    d.polygon([(x + 33, sea - 24), (x + 20, sea - 8), (x + 33, sea - 8)],
              fill=(168, 148, 112))
    for i in range(3):
        d.line((x + 8 + i * 28, sea + 8, x + 24 + i * 28, sea + 8),
               fill=(52, 96, 134))


def art_thermo(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    _sky(d, box, (34, 22, 24), (14, 12, 16))
    for i in range(3):
        d.arc((x + 44, y + 8 + i * 6, x + 96, y + 26 + i * 6), 200, 340,
              fill=(150, 66, 44))
    tx = x + 22
    d.rounded_rectangle((tx, y + 8, tx + 12, y + h - 20), 6,
                        outline=(196, 206, 216), width=2, fill=(22, 26, 34))
    d.ellipse((tx - 6, y + h - 30, tx + 18, y + h - 6),
              outline=(196, 206, 216), width=2, fill=(22, 26, 34))
    d.rectangle((tx + 4, y + 16, tx + 8, y + h - 24), fill=(228, 74, 54))
    d.ellipse((tx + 1, y + h - 26, tx + 11, y + h - 16), fill=(228, 74, 54))
    for i in range(4):
        yy = y + 18 + i * 10
        d.line((tx + 14, yy, tx + 20, yy), fill=(200, 170, 110))
    gx, gy = x + w - 24, y + h - 30
    d.ellipse((gx - 14, gy - 14, gx + 14, gy + 14), fill=(30, 72, 96),
              outline=(70, 130, 150))
    d.arc((gx - 10, gy - 10, gx + 10, gy + 10), 30, 150, fill=(70, 140, 110))
    d.line((gx - 12, gy + 2, gx + 12, gy + 2), fill=(70, 140, 110))


def art_probe(img, box, color):
    d = ImageDraw.Draw(img)
    x, y, w, h = box
    _sky(d, box, (10, 14, 26), (6, 8, 14))
    for sx, sy in [(14, 14), (34, 8), (58, 18), (84, 10), (100, 22),
                   (20, 30), (70, 30)]:
        d.ellipse((x + sx, y + sy, x + sx + 2, y + sy + 2), fill=(196, 208, 226))
    d.ellipse((x - 30, y + h - 24, x + w + 30, y + h + 56), fill=(30, 74, 110))
    d.arc((x - 30, y + h - 24, x + w + 30, y + h + 56), 200, 340,
          fill=(70, 130, 170), width=2)
    cx, cy = x + w / 2, y + h / 2 - 6
    d.rectangle((cx - 10, cy - 8, cx + 10, cy + 10), fill=(120, 128, 142))
    d.rectangle((cx - 10, cy - 8, cx + 10, cy - 2), fill=(176, 184, 198))
    d.arc((cx - 16, cy - 26, cx + 16, cy - 4), 200, 340,
          fill=(206, 214, 226), width=2)
    d.line((cx, cy - 12, cx, cy - 4), fill=(206, 214, 226), width=2)
    for sgn in (-1, 1):
        px = cx + sgn * 12
        d.polygon([(px, cy - 6), (px + sgn * 26, cy - 14),
                   (px + sgn * 26, cy + 4), (px, cy + 8)],
                  fill=(32, 48, 84), outline=(90, 130, 180))
        for k in range(1, 4):
            xx = px + sgn * k * 7
            d.line((xx, cy - 9, xx, cy + 7), fill=(70, 104, 150))
    d.line((cx, cy - 8, cx - 8, cy - 20), fill=(196, 204, 218))
    d.ellipse((cx - 10, cy - 22, cx - 6, cy - 18), fill=(236, 120, 90))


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


def draw_art_scaled(img, name, box, color, src_w=392, src_h=184):
    """Render art at its native size then resize to fit box."""
    x, y, w, h = box
    layer = Image.new("RGBA", (src_w, src_h), (0, 0, 0, 0))
    ART[name](layer, (0, 0, src_w, src_h), color)
    layer = layer.resize((w, h), Image.LANCZOS)
    img.alpha_composite(layer, (int(x), int(y)))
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
             summary="Paris, Copenhagen sign deal", why="First Europe nuclear pact",
             src="REUTERS", chip="CONFIRMED", region="EUROPE"),
        dict(art="church", title="Pope decries arson",
             summary="Settler attacks on churches", why="Holy sites under attack",
             src="AP", chip="CONFIRMED", region="EUROPE"),
    ], [
        ("Berlin summons Russia", "EUROPE"),
        ("Russia summons UK, Paris", "EUROPE"),
        ("EU curbs Russian visas", "EUROPE"),
        ("Norway drops Nobel chair", "EUROPE"),
        ("EU: Meta failed on ads", "EUROPE"),
    ]),
    ("MIDDLE EAST", [
        dict(art="tanker", title="Tanker hits a mine",
             summary="Blast and fire off Hormuz", why="Hormuz risk lifts oil prices",
             src="REUTERS", chip="CONFIRMED", region="MIDDLE EAST"),
        dict(art="tents", title="Gaza tents hit by floods",
             summary="20,000+ tents; children drown", why="Gaza floods deepen crisis",
             src="AP", chip="REPORTED", region="MIDDLE EAST"),
    ], [
        ("Houthi debris hits Riyadh", "MIDDLE EAST"),
        ("Syria navy chief killed", "MIDDLE EAST"),
        ("500 stabilisation troops", "MIDDLE EAST"),
        ("Israel tests Arrow-4", "MIDDLE EAST"),
        ("Eisenkot sets deadline", "MIDDLE EAST"),
    ]),
    ("AMERICAS", [
        dict(art="chart", title="Jobless claims: 181,000",
             summary="Lowest weekly level since 1969", why="Labor market stays tight",
             src="AP", chip="CONFIRMED", region="NORTH AMERICA"),
        dict(art="chip", title="US Senate probes Nvidia on chips",
             summary="Huang says some chips reached China", why="Chip curbs test US-China",
             src="REUTERS", chip="CLAIM", region="NORTH AMERICA"),
    ], [
        ("Bitcoin hits two-year low", "FINANCE"),
        ("Court split on arms bans", "NORTH AMERICA"),
        ("Canada misses 2030 goal", "NORTH AMERICA"),
        ("BHP: $8.7bn Argentina", "LATIN AMERICA"),
        ("Hasan execution cleared", "NORTH AMERICA"),
        ("Treasury cuts UBL on Iran", "FINANCE"),
    ]),
    ("ASIA-PACIFIC", [
        dict(art="parliament", title="India backs 850 seats",
             summary="Upper house expands lower house", why="Largest lower house yet",
             src="AFP", chip="CONFIRMED", region="ASIA"),
        dict(art="gavel", title="Ex-first lady jailed 5 yrs",
             summary="South Korea's Kim Keon Hee", why="First jailed ex-first lady",
             src="AFP", chip="CONFIRMED", region="ASIA"),
    ], [
        ("Kim Jong Un leaves China", "ASIA"),
        ("M5.3 quake Queensland", "PACIFIC"),
        ("37 dead in West Papua", "ASIA"),
        ("Nepal: 3,915 dead", "ASIA"),
    ]),
    ("AFRICA", [
        dict(art="walk", title="1,725 flee to Burundi",
             summary="Congo fighting drives them out", why="Congo war drives exodus",
             src="UN", chip="", region="AFRICA"),
        dict(art="boat", title="Mauritania toll: 224",
             summary="Death toll rises to 224", why="Sea route still deadly",
             src="AFP", chip="REPORTED", region="AFRICA"),
    ], [
        ("Drone hits UN guesthouse", "AFRICA"),
    ]),
    ("PLANET & TECH", [
        dict(art="thermo", title="November breaches 2°C",
             summary="+2.05°C, first month above 2", why="First 2C month on record",
             src="UN", chip="CONFIRMED", region="CLIMATE"),
        dict(art="probe", title="Clipper passes Earth",
             summary="Gravity assist at 20:14 UTC", why="Rare Earth flyby tests",
             src="AP", chip="", region="SPACE"),
    ], [
        ("Record El Nino strength", "CLIMATE"),
        ("Chess game 8 drawn 5-3", "GLOBAL"),
        ("Gemini 4: real-time AI", "GLOBAL"),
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
    ("+2.05°C", "Nov above pre-industrial", True),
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
    spaced(d, (PAD + 2, 101), "36 STORIES · %d REGIONS · 12 ILLUSTRATED" % REGION_COUNT,
           f_sub2, (128, 138, 152), 1.2)

    sx, sy, sd = 898, 16, 80
    d.ellipse((sx, sy, sx + sd, sy + sd), outline=(122, 100, 60), width=1)
    d.ellipse((sx + 6, sy + 6, sx + sd - 6, sy + sd - 6), outline=(72, 62, 44), width=1)
    text(d, (sx + sd / 2, sy + 12), "36", font(SANS_B, 32), GOLD, anchor="ma")
    text(d, (sx + sd / 2, sy + 48), "STORIES", font(SANS_B, 8), (206, 184, 142), anchor="ma")
    text(d, (sx + sd / 2, sy + 59), "%d REGIONS" % REGION_COUNT, font(SANS, 7),
         (150, 142, 122), anchor="ma")

    d.line((PAD, 112, W - PAD, 112), fill=RULE)

    # ---------------- lead banner
    lpanel = (PAD, 120, W - PAD, 240)
    draw_art_scaled(img, "kyiv", (PAD, 120, 256, 120), RED)
    d = ImageDraw.Draw(img)
    d.rectangle((PAD, 120, PAD + 256, 240), outline=RULE, width=1)
    rr(d, (PAD + 8, 126, PAD + 96, 140), 3, fill=(18, 12, 14))
    text(d, (PAD + 13, 129), "OBOLON, KYIV", font(SANS_B, 8), (252, 196, 156))

    tx = PAD + 272
    tmax = W - PAD - tx
    f_lead = font(SERIF_B, 28)
    text(d, (tx, 124), LEAD["title"], f_lead, TEXT, panel=lpanel)
    f_sum = font(SANS, 13)
    sum_lines = wrap(LEAD["summary"], f_sum, tmax)
    sy2 = 160
    for ln in sum_lines[:3]:
        text(d, (tx, sy2), ln, f_sum, (206, 211, 219), panel=lpanel)
        sy2 += 16
    chip(d, tx, 200, "CONFIRMED", GREEN, panel=lpanel)
    text(d, (tx + 76, 201), "REUTERS · 3 DEC 2026", font(SANS_B, 8),
         (132, 142, 156), panel=lpanel)
    if len(sum_lines) > 3:
        ERRORS.append("LEADSUM wraps to %d > 3" % len(sum_lines))

    # ---------------- numbers strip (left) + not-3-december box (right)
    ny = 246
    npanel = (PAD, ny, 642, 340)
    text(d, (PAD, ny), "DAY IN NUMBERS", font(SANS_B, 13), GOLD, panel=npanel)
    d.line((PAD + 124, ny + 8, 630, ny + 8), fill=(82, 68, 44))
    f_num = font(SANS_B, 20)
    f_lab = font(SANS, 9.5)
    cell = 155
    num_y = ny + 22
    for i, (num, lab, accent) in enumerate(NUMBERS):
        col = i % 4
        row = i // 4
        cx = PAD + col * cell
        cy = num_y + row * 36
        text(d, (cx, cy), num, f_num, (242, 198, 100) if accent else TEXT, panel=npanel)
        lab_lines = wrap(lab, f_lab, cell - 10)
        if len(lab_lines) > 1:
            ERRORS.append("NUMLABEL %r -> %d lines" % (lab, len(lab_lines)))
        text(d, (cx, cy + 22), lab_lines[0], f_lab, MUTED, panel=npanel)
    d.line((642, ny + 2, 642, 338), fill=(44, 50, 60))

    tpanel = (654, ny, W - PAD, 340)
    rr(d, tpanel, 4, fill=(24, 17, 19), outline=(112, 50, 46), width=1)
    text(d, (666, ny + 7), "NOT 3 DECEMBER", font(SANS_B, 12), (238, 122, 112),
         panel=tpanel)
    d.line((776, ny + 15, W - PAD - 12, ny + 15), fill=(84, 40, 38))
    text(d, (666, ny + 22), "Old news, wrongly dated - left out",
         font(SANS, 9), (168, 140, 138), panel=tpanel)
    for i, (what, when) in enumerate(TRAPS):
        col = i % 2
        row = i // 2
        ix = 666 + col * 166
        iy = ny + 40 + row * 21
        d.ellipse((ix, iy + 4, ix + 5, iy + 9), fill=(122, 60, 56))
        text(d, (ix + 8, iy), what, font(SANS, 9.5), (222, 210, 206), panel=tpanel)
        text(d, (ix + 160, iy), when, font(SANS_B, 9.5), (238, 132, 120),
             anchor="ra", panel=tpanel)

    # ---------------- 12 scene cards, 3 columns x 4 rows
    all_cards = [st for _, cards, _ in BANDS for st in cards]
    colw = 318
    gap = 12
    CARD_H = 95
    card_y = 344
    for idx, st in enumerate(all_cards):
        col = idx % 3
        row = idx // 3
        cx = PAD + col * (colw + gap)
        cy = card_y + row * (CARD_H + 4)
        cpanel = (cx, cy, cx + colw, cy + CARD_H)
        rc = RC[st["region"]]
        d.rounded_rectangle(cpanel, 4, fill=CARD, outline=(38, 46, 58), width=1)
        d.rectangle((cx, cy + 8, cx + 3, cy + CARD_H - 8), fill=rc)
        draw_art(img, st["art"], (cx + 7, cy + 6, 110, 83), rc)
        d = ImageDraw.Draw(img)

        txx = cx + 125
        tww = colw - 125 - 8
        f_h = font(SANS_B, 17)
        hl = wrap(st["title"], f_h, tww)
        if len(hl) > 2:
            ERRORS.append("CARDHEAD %r -> %d lines" % (st["title"], len(hl)))
        yy = cy + 3
        for ln in hl[:2]:
            text(d, (txx, yy), ln, f_h, TEXT, panel=cpanel)
            yy += 17

        f_s = font(SANS, 13.5)
        sl = wrap(st["summary"], f_s, tww)
        if len(sl) > 2:
            ERRORS.append("CARDSUM %r -> %d lines" % (st["summary"], len(sl)))
        yy = cy + 38
        for ln in sl[:2]:
            text(d, (txx, yy), ln, f_s, (184, 194, 208), panel=cpanel)
            yy += 14

        f_w = font(SANS_B, 11.5)
        text(d, (txx, cy + 67), st["why"], f_w, (238, 196, 118), panel=cpanel)

        f_src = font(SANS_B, 8)
        text(d, (txx, cy + 81), st["src"], f_src, (128, 140, 156), panel=cpanel)
        if st["chip"]:
            chip(d, txx + tw(f_src, st["src"]) + 6, cy + 80, st["chip"],
                 GREEN if st["chip"] == "CONFIRMED" else (232, 162, 84),
                 panel=cpanel)

    # ---------------- 24 briefs, 4 columns x 6 rows
    all_briefs = [(b, reg) for _, _, briefs in BANDS for b, reg in briefs]
    f_b = font(SANS_B, 15.5)
    brief_y = 742
    step = 246
    bpanel = (PAD, brief_y, W - PAD, brief_y + 104)
    for i, (b, reg) in enumerate(all_briefs):
        col = i % 4
        row = i // 4
        bx = PAD + col * step
        by = brief_y + row * 17
        d.ellipse((bx + 1, by + 5, bx + 6, by + 10), fill=RC[reg])
        text(d, (bx + 9, by), b, f_b, (216, 221, 229), panel=bpanel)

    # ---------------- world strip
    wy = 848
    d.line((PAD, wy - 8, W - PAD, wy - 8), fill=(42, 50, 60))
    draw_world(img, (PAD, wy, W - 2 * PAD, 42))
    d = ImageDraw.Draw(img)
    text(d, (PAD, wy + 46), "REGIONS", font(SANS_B, 8), (110, 122, 136))
    f_lg = font(SANS_B, 7.5)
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
        ly2 = wy + 56 + ri * 12
        for rname, label, col, lw in row:
            d.rounded_rectangle((lx2, ly2 + 2, lx2 + 7, ly2 + 9), 1, fill=col)
            text(d, (lx2 + 11, ly2), label, f_lg, (216, 222, 231))
            lx2 += lw + GAP
        if lx2 > W - PAD:
            ERRORS.append("LEGEND overflow %.1f" % (lx2 - (W - PAD)))

    # ---------------- footer
    d.line((PAD, 942, W - PAD, 942), fill=(42, 50, 60))
    text(d, (PAD, 952),
         "Every event reported Thursday 3 December 2026 - Reuters, AP, AFP, UN agencies",
         font(SANS, 10), (152, 162, 176))
    text(d, (W - PAD, 952), "%d REGIONS · news-image-20261203" % REGION_COUNT,
         font(SANS, 9), (98, 106, 118), anchor="ra")
    d.rectangle((0, H - 4, W, H), fill=(58, 48, 32))

    LOG.append("cards_end=%d briefs_end=%d world=%d total=%d cards=%d counts=%s"
               % (card_y + 4 * (CARD_H + 4), brief_y + 96, wy, STORY_COUNT,
                  len(all_cards), REGION_COUNTS))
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

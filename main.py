#!/usr/bin/env python3
"""Cutest Cat Photo Contest entry: hand-drawn vector-style illustration of an
orange tabby kitten curled beside a ball of yarn, drawn entirely with PIL.

Deterministic: fixed seed, no time/randomness in the output.
Output: /output/entry.png (1024x1024 PNG, well under 1 MiB).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

W = H = 1024
random.seed(42)

# ---- palette -------------------------------------------------------------
SKY_TOP = (255, 214, 150)
SKY_MID = (255, 190, 128)
FLOOR = (247, 196, 138)
FLOOR_DARK = (238, 178, 118)
SUN = (255, 236, 170)
ORANGE = (244, 164, 96)
ORANGE_DARK = (226, 138, 66)
ORANGE_LIGHT = (255, 200, 140)
CREAM = (255, 240, 214)
STRIPE = (205, 118, 48)
PINK = (244, 150, 160)
PINK_DARK = (232, 110, 130)
EYE = (96, 62, 18)
YARN = (232, 84, 96)
YARN_DARK = (198, 58, 74)
YARN_LIGHT = (255, 140, 150)
GREEN = (122, 178, 110)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def ellipse(draw, cx, cy, rx, ry, **kw):
    draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], **kw)


def main():
    img = Image.new("RGB", (W, H), SKY_TOP)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- warm sunny sky gradient --------------------------------------
    for y in range(720):
        t = y / 720.0
        d.line([(0, y), (W, y)], fill=lerp(SKY_TOP, SKY_MID, t))

    # ---- soft sun rays from top-left -----------------------------------
    rays = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rays)
    cx, cy = 180, 130
    for i in range(12):
        a = math.radians(i * 30 + 8)
        x2 = cx + math.cos(a) * 1400
        y2 = cy + math.sin(a) * 1400
        x3 = cx + math.cos(a + 0.10) * 1400
        y3 = cy + math.sin(a + 0.10) * 1400
        rd.polygon([(cx, cy), (x2, y2), (x3, y3)], fill=(255, 240, 190, 16))
    rays = rays.filter(ImageFilter.GaussianBlur(12))
    img.paste(rays, (0, 0), rays)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- sun ------------------------------------------------------------
    ellipse(d, cx, cy, 92, 92, fill=SUN, outline=(255, 214, 120), width=6)
    ellipse(d, cx, cy, 70, 70, fill=(255, 244, 200))

    # ---- floor ----------------------------------------------------------
    d.rectangle([0, 700, W, H], fill=FLOOR)
    d.rectangle([0, 700, W, 712], fill=FLOOR_DARK)
    # soft floor shadow under the scene
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse([240, 880, 830, 950], fill=(180, 110, 60, 70))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    img.paste(shadow, (0, 0), shadow)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- tiny flowers on the floor --------------------------------------
    for fx, fy, s in [(120, 780, 14), (905, 800, 16), (90, 920, 12),
                      (950, 930, 13), (700, 950, 11)]:
        for k in range(5):
            a = math.radians(k * 72 - 90)
            ellipse(d, fx + math.cos(a) * s * 0.75, fy + math.sin(a) * s * 0.75,
                    s * 0.45, s * 0.45, fill=(255, 255, 255))
        ellipse(d, fx, fy, s * 0.42, s * 0.42, fill=(255, 205, 90))
        d.line([(fx, fy + s), (fx, fy + s + 26)], fill=GREEN, width=4)

    # ---- yarn ball (right side, the kitten's toy) -----------------------
    yx, yy, yr = 745, 800, 118
    ellipse(d, yx, yy, yr, yr, fill=YARN)
    # criss-cross wrap strands so it reads as yarn, not a plain ball
    for k in range(9):
        a0 = math.radians(-80 + k * 20)
        d.arc([yx - yr + 6, yy - yr + 6, yx + yr - 6, yy + yr - 6],
              start=math.degrees(a0), end=math.degrees(a0) + 150,
              fill=YARN_DARK, width=9)
    for k in range(6):
        a0 = math.radians(-55 + k * 28)
        d.arc([yx - yr + 30, yy - yr + 30, yx + yr - 30, yy + yr - 30],
              start=math.degrees(a0), end=math.degrees(a0) + 120,
              fill=YARN_LIGHT, width=6)
    # loose yarn strand curling toward the kitten
    pts = []
    for t in range(0, 101):
        tt = t / 100.0
        x = 645 - tt * 60 + math.sin(tt * 9) * 16
        y = 878 + tt * 40 + math.cos(tt * 7) * 10
        pts.append((x, y))
    d.line(pts, fill=YARN_DARK, width=7, joint="curve")
    # strand end curl
    d.arc([560, 900, 610, 940], start=200, end=20, fill=YARN_DARK, width=7)

    # ---- kitten tail, smoothly curled around the body ------------------
    # thick smooth arc instead of a bent polyline
    d.arc([180, 760, 360, 920], start=250, end=145, fill=ORANGE_DARK, width=36)
    d.arc([180, 760, 360, 920], start=250, end=145, fill=ORANGE, width=26)
    # tail tip tuft
    ellipse(d, 252, 782, 20, 18, fill=ORANGE)
    # stripes crossing the visible tail band (angles 100/120/140 deg on the arc)
    for deg in (100, 120, 140):
        a = math.radians(deg)
        ux, uy = math.cos(a), math.sin(a)
        d.line([(270 + 70 * ux, 840 + 62 * uy),
                (270 + 110 * ux, 840 + 98 * uy)], fill=STRIPE, width=6)

    # ---- kitten body (sitting, slightly curled) -------------------------
    ellipse(d, 470, 760, 165, 150, fill=ORANGE)
    # belly patch
    ellipse(d, 470, 800, 105, 100, fill=CREAM)
    # back stripes
    for sx, sy, ln in [(360, 660, 46), (420, 640, 52), (485, 636, 52), (550, 648, 48)]:
        d.line([(sx, sy), (sx + 8, sy + ln)], fill=STRIPE, width=10)
    # side stripes
    for sx, sy in [(330, 730), (335, 780)]:
        d.line([(sx, sy), (sx + 34, sy + 6)], fill=STRIPE, width=9)

    # ---- front paws tucked together -------------------------------------
    ellipse(d, 420, 880, 52, 34, fill=ORANGE)
    ellipse(d, 520, 880, 52, 34, fill=ORANGE)
    ellipse(d, 420, 886, 34, 20, fill=CREAM)
    ellipse(d, 520, 886, 34, 20, fill=CREAM)
    for px in (420, 520):
        d.line([(px - 14, 872), (px - 14, 896)], fill=STRIPE, width=4)
        d.line([(px + 2, 872), (px + 2, 896)], fill=STRIPE, width=4)
        d.line([(px + 18, 872), (px + 18, 896)], fill=STRIPE, width=4)

    # ---- head ------------------------------------------------------------
    # ears (behind head)
    d.polygon([(330, 560), (300, 400), (420, 480)], fill=ORANGE)
    d.polygon([(610, 560), (640, 400), (520, 480)], fill=ORANGE)
    d.polygon([(340, 530), (322, 432), (398, 482)], fill=PINK)
    d.polygon([(600, 530), (618, 432), (542, 482)], fill=PINK)
    # ear stripes
    d.line([(318, 452), (352, 470)], fill=STRIPE, width=6)
    d.line([(622, 452), (588, 470)], fill=STRIPE, width=6)

    # head circle
    ellipse(d, 470, 560, 175, 160, fill=ORANGE)
    # forehead stripes
    for sx in (420, 470, 520):
        d.line([(sx, 410), (sx + 4, 452)], fill=STRIPE, width=9)
    # cheek fluff
    ellipse(d, 330, 610, 42, 34, fill=ORANGE_LIGHT)
    ellipse(d, 610, 610, 42, 34, fill=ORANGE_LIGHT)
    # muzzle
    ellipse(d, 470, 640, 78, 52, fill=CREAM)

    # ---- big round eyes with highlights ---------------------------------
    for ex in (398, 542):
        ellipse(d, ex, 545, 46, 52, fill=(255, 255, 255))
        ellipse(d, ex, 545, 38, 44, fill=(150, 90, 40))
        ellipse(d, ex, 548, 26, 30, fill=EYE)
        ellipse(d, ex - 10, 530, 11, 13, fill=(255, 255, 255))
        ellipse(d, ex + 12, 562, 5, 6, fill=(255, 255, 255))
    # ---- pink nose + mouth ----------------------------------------------
    d.polygon([(470, 606), (446, 626), (494, 626)], fill=PINK_DARK)
    d.polygon([(470, 608), (450, 624), (490, 624)], fill=PINK)
    d.arc([438, 626, 470, 664], start=10, end=170, fill=STRIPE, width=5)
    d.arc([470, 626, 502, 664], start=10, end=170, fill=STRIPE, width=5)
    # tiny tongue peeking out
    ellipse(d, 470, 668, 14, 10, fill=(255, 150, 170))

    # ---- whiskers ---------------------------------------------------------
    for wy, dx in [(620, -1), (640, -1), (660, -1)]:
        d.line([(352, wy), (352 + dx * 105, wy - 22)], fill=(120, 80, 50), width=4)
    for wy, dx in [(620, 1), (640, 1), (660, 1)]:
        d.line([(588, wy), (588 + dx * 105, wy - 22)], fill=(120, 80, 50), width=4)

    # ---- blush ------------------------------------------------------------
    ellipse(d, 348, 636, 26, 16, fill=(255, 170, 170))
    ellipse(d, 592, 636, 26, 16, fill=(255, 170, 170))

    # ---- sparkles ---------------------------------------------------------
    for sx, sy, s in [(150, 300, 16), (880, 260, 14), (830, 430, 11), (120, 480, 12)]:
        d.line([(sx - s, sy), (sx + s, sy)], fill=(255, 255, 255), width=4)
        d.line([(sx, sy - s), (sx, sy + s)], fill=(255, 255, 255), width=4)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out_path = os.path.join(out_dir, "entry.png")
    img.save(out_path, format="PNG", optimize=True)
    # only chmod the file this program itself created, never the output dir
    os.chmod(out_path, 0o644)
    print("wrote", out_path, img.size)


if __name__ == "__main__":
    main()

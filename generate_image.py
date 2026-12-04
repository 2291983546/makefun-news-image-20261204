#!/usr/bin/env python3
"""Generate entry.png: a newspaper front page summing up world news of
Friday 4 December 2026. Pure PIL drawing + real headlines, no network.
Output: 1024x1024 PNG, well under the 1 MiB cap."""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 247, 240)
INK = (18, 18, 18)
RED = (178, 34, 34)
NAVY = (16, 32, 64)
GOLD = (176, 141, 45)
GREY = (110, 108, 100)
LIGHT = (238, 235, 228)
BLUE = (30, 80, 160)
ORANGE = (214, 96, 20)
SMOKE = (120, 118, 112)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def burst(d, cx, cy, r, color):
    # explosion starburst: 12 spikes
    pts = []
    for i in range(24):
        ang = math.radians(i * 15)
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=color)


def kyiv_skyline(d, x, y, w, h):
    # night skyline, one tower burning: smoke plume + orange burst
    d.rectangle([x, y, x + w, y + h], fill=(14, 22, 44))
    for sx, sy, sr in [(24, 26, 2), (70, 44, 1), (130, 20, 2), (180, 52, 1),
                       (240, 28, 2), (300, 40, 1), (330, 18, 2)]:
        d.ellipse([x + sx - sr, y + sy - sr, x + sx + sr, y + sy + sr],
                  fill=(255, 255, 255))
    base = y + h - 12
    for bx, bh, bw2 in [(10, 60, 34), (52, 96, 30), (90, 74, 36), (134, 118, 28),
                        (170, 88, 34), (212, 130, 30), (250, 96, 34), (292, 70, 30),
                        (330, 52, 22)]:
        d.rectangle([x + bx, base - bh, x + bx + bw2, base], fill=(38, 52, 86))
        for wy in range(4):
            for wx in range(2):
                d.rectangle([x + bx + 5 + wx * 12, base - bh + 8 + wy * 16,
                             x + bx + 9 + wx * 12, base - bh + 12 + wy * 16],
                            fill=(240, 200, 90))
    # burning tower: orange burst + smoke rings
    bx = x + 212
    burst(d, bx + 15, base - 150, 34, ORANGE)
    burst(d, bx + 15, base - 150, 18, (255, 200, 60))
    for i, (sx, sy, sr) in enumerate([(0, -190, 16), (14, -216, 20), (-6, -238, 24)]):
        d.ellipse([bx + 15 + sx - sr, base + sy - sr, bx + 15 + sx + sr,
                   base + sy + sr], fill=SMOKE)
    pass  # no caption: the panel header already names the story


def chip(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    cx, cy = x + w // 2, y + h // 2
    # pins
    for i in range(6):
        px = x + 18 + i * 16
        d.line([px, y - 12, px, y + 8], fill=GOLD, width=3)
        d.line([px, y + h - 8, px, y + h + 12], fill=GOLD, width=3)
    for i in range(4):
        py = y + 18 + i * 22
        d.line([x - 12, py, x + 8, py], fill=GOLD, width=3)
        d.line([x + w - 8, py, x + w + 12, py], fill=GOLD, width=3)
    d.rectangle([cx - 42, cy - 42, cx + 42, cy + 42], fill=(8, 18, 44),
                outline=GOLD, width=3)
    d.text((cx, cy - 8), "AI", font=font(SANS_B, 34), fill=GOLD, anchor="ma")
    d.text((cx, cy + 22), "CHIP", font=font(SANS_B, 16), fill=(200, 200, 200),
           anchor="ma")


def parliament(d, x, y, w, h, color):
    # domed parliament: circular colonnade + dome
    d.rectangle([x, y, x + w, y + h], fill=(250, 247, 240))
    bw = w
    d.rectangle([x + 8, y + h * 0.78, x + bw - 8, y + h], fill=color)
    for i in range(9):
        cx = x + bw * (0.08 + i * 0.105)
        d.rectangle([cx - 4, y + h * 0.56, cx + 4, y + h * 0.78], fill=color)
    d.rectangle([x + bw * 0.06, y + h * 0.50, x + bw * 0.94, y + h * 0.56],
                fill=color)
    d.pieslice([x + bw * 0.34, y + h * 0.06, x + bw * 0.66, y + h * 0.52],
               180, 360, fill=color)
    d.rectangle([x + bw * 0.47, y + h * 0.01, x + bw * 0.53, y + h * 0.10],
                fill=color)


def gavel(d, x, y, w, h):
    # judge's gavel: horizontal head, handle down to the right, on a block
    d.rectangle([x, y, x + w, y + h], fill=(250, 247, 240))
    cx, cy = x + w // 2, y + h // 2 - 14
    d.rectangle([cx - 62, cy - 26, cx + 6, cy + 2], fill=(120, 78, 30),
                outline=INK, width=2)
    d.line([cx + 2, cy - 12, cx + 52, cy + 42], fill=(90, 58, 20), width=12)
    d.rectangle([cx - 58, cy + 52, cx + 58, cy + 66], fill=(150, 104, 44),
                outline=INK, width=2)


def medal(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 247, 240))
    cx, cy = x + w // 2, y + h // 2 - 6
    d.ellipse([cx - 46, cy - 46, cx + 46, cy + 46], fill=GOLD, outline=INK,
              width=2)
    d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], outline=(255, 255, 255),
              width=2)
    d.text((cx, cy - 16), "NOBEL", font=font(SANS_B, 18), fill=INK, anchor="ma")
    d.text((cx, cy + 6), "PEACE", font=font(SANS_B, 18), fill=INK, anchor="ma")
    d.line([cx - 30, cy + 46, cx - 46, cy + 66], fill=RED, width=6)
    d.line([cx + 30, cy + 46, cx + 46, cy + 66], fill=RED, width=6)


img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# ---------- masthead ----------
d.rectangle([0, 0, W, 96], fill=INK)
d.text((W // 2, 12), "THE WORLD IN ONE IMAGE", font=font(SERIF_B, 44),
       fill=(255, 255, 255), anchor="ma")
d.text((W // 2, 66), "FRIDAY, DECEMBER 4, 2026  ·  THE DAY'S WORLD NEWS",
       font=font(SANS_B, 16), fill=(200, 190, 150), anchor="ma")
d.line([28, 104, W - 28, 104], fill=INK, width=2)

# ---------- lead: Kyiv mall strike ----------
lx, ly, lw, lh = 28, 118, W - 56, 330
d.rectangle([lx, ly, lx + lw, ly + lh], outline=INK, width=2)
d.rectangle([lx, ly, lx + lw, ly + 34], fill=RED)
d.text((lx + 16, ly + 6), "WAR IN UKRAINE  ·  THE LEAD STORY", font=font(SANS_B, 17),
       fill=(255, 255, 255))
tx = lx + 20
ty = ly + 48
d.text((tx, ty), "KYIV MALL HIT", font=font(SERIF_B, 54), fill=INK)
d.text((tx, ty + 64), "FOUR KILLED", font=font(SERIF_B, 54), fill=INK)
d.text((tx, ty + 142), "Russia's third straight day of",
       font=font(SERIF, 25), fill=INK)
d.text((tx, ty + 172), "aerial attacks on Ukraine;",
       font=font(SERIF, 25), fill=INK)
d.text((tx, ty + 210), "the German embassy was",
       font=font(SERIF_I, 22), fill=GREY)
d.text((tx, ty + 238), "also hit in the barrage.",
       font=font(SERIF_I, 22), fill=GREY)
kyiv_skyline(d, lx + lw - 380, ly + 48, 360, 250)

# ---------- row 2 ----------
ry, rh = 464, 252
pw = (W - 56 - 16) // 2
# Nvidia chips
x0 = 28
d.rectangle([x0, ry, x0 + pw, ry + rh], outline=INK, width=2)
d.rectangle([x0, ry, x0 + pw, ry + 30], fill=NAVY)
d.text((x0 + 14, ry + 5), "TECH  ·  SENATE HEARING", font=font(SANS_B, 15),
       fill=(255, 255, 255))
chip(d, x0 + pw - 168, ry + 44, 130, 92, )
d.text((x0 + 16, ry + 108), "NVIDIA CHIPS", font=font(SERIF_B, 38), fill=INK)
d.text((x0 + 16, ry + 152), "DIVERTED TO CHINA", font=font(SERIF_B, 34), fill=INK)
for i, ln in enumerate(wrap(d, "Huang admits some AI chips reached China through a complex supply chain.", font(SERIF, 21), pw - 32)):
    d.text((x0 + 16, ry + 196 + i * 26), ln, font=font(SERIF, 21), fill=INK)
# India bill
x1 = 28 + pw + 16
d.rectangle([x1, ry, x1 + pw, ry + rh], outline=INK, width=2)
d.rectangle([x1, ry, x1 + pw, ry + 30], fill=NAVY)
d.text((x1 + 14, ry + 5), "INDIA  ·  PARLIAMENT", font=font(SANS_B, 15),
       fill=(255, 255, 255))
parliament(d, x1 + pw - 190, ry + 40, 170, 66, NAVY)
d.text((x1 + 16, ry + 108), "INDIA PASSES", font=font(SERIF_B, 38), fill=INK)
d.text((x1 + 16, ry + 152), "WOMEN'S SEATS BILL", font=font(SERIF_B, 34), fill=INK)
for i, ln in enumerate(wrap(d, "Rajya Sabha votes 177–65; delimitation to 850 seats, a third reserved for women.", font(SERIF, 21), pw - 32)):
    d.text((x1 + 16, ry + 196 + i * 26), ln, font=font(SERIF, 21), fill=INK)

# ---------- row 3 ----------
ry3, rh3 = 732, 168
# Bolton
d.rectangle([x0, ry3, x0 + pw, ry3 + rh3], outline=INK, width=2)
d.rectangle([x0, ry3, x0 + pw, ry3 + 28], fill=RED)
d.text((x0 + 14, ry3 + 4), "WASHINGTON  ·  COURTS", font=font(SANS_B, 15),
       fill=(255, 255, 255))
gavel(d, x0 + pw - 150, ry3 + 34, 132, 118)
d.text((x0 + 16, ry3 + 40), "BOLTON FACES", font=font(SERIF_B, 32), fill=INK)
d.text((x0 + 16, ry3 + 76), "FIVE YEARS", font=font(SERIF_B, 32), fill=INK)
d.text((x0 + 16, ry3 + 118), "Prosecutors seek five years over",
       font=font(SERIF, 20), fill=GREY)
d.text((x0 + 16, ry3 + 142), "classified files; sentencing today.",
       font=font(SERIF, 20), fill=GREY)
# Nobel
d.rectangle([x1, ry3, x1 + pw, ry3 + rh3], outline=INK, width=2)
d.rectangle([x1, ry3, x1 + pw, ry3 + 28], fill=NAVY)
d.text((x1 + 14, ry3 + 4), "OSLO  ·  NOBEL PRIZE", font=font(SANS_B, 15),
       fill=(255, 255, 255))
medal(d, x1 + pw - 126, ry3 + 34, 96, 96)
d.text((x1 + 16, ry3 + 40), "NOBEL CHIEF", font=font(SERIF_B, 30), fill=INK)
d.text((x1 + 16, ry3 + 74), "OUSTED", font=font(SERIF_B, 30), fill=INK)
for i, ln in enumerate(wrap(d, "Norway denies Frydnes a second term; Trump calls it 'politically controlled'.", font(SERIF, 19), pw - 170)):
    d.text((x1 + 16, ry3 + 104 + i * 21), ln, font=font(SERIF, 19), fill=GREY)

# ---------- bottom strip ----------
by = 916
d.line([28, by, W - 28, by], fill=INK, width=2)
d.text((28, by + 10), "ALSO TODAY", font=font(SANS_B, 17), fill=RED)
items = [
    "El Niño to persist into 2027, WMO warns",
    "Mexico arrests 13 officials in Operation Enjambre",
    "Gold hits $3,756 an ounce; Harry loses security case",
]
y = by + 34
for it in items:
    d.text((44, y), "•  " + it, font=font(SERIF, 20), fill=INK)
    y += 24
d.text((W - 28, H - 22), "Compiled from the day's reporting  ·  December 4, 2026",
       font=font(SANS, 13), fill=GREY, anchor="ra")

img.save("entry.png", "PNG", optimize=True)
print("saved entry.png", img.size)
import os
print("bytes:", os.path.getsize("entry.png"))

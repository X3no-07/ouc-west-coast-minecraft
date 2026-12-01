#!/usr/bin/env python3
"""Render full-campus top-down plan from the v11 world (staging-v11)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from render_v5 import TopMaps, font, MARKERS, LEGEND, read_region
from render_v11 import top_image, WORLD, OUT
from PIL import Image, ImageDraw

tm = TopMaps(WORLD)
xs, zs = [], []
for rf in sorted((WORLD / "region").glob("r.*.*.mca")):
    rx, rz = int(rf.name.split(".")[1]), int(rf.name.split(".")[2])
    region = read_region(rf)
    for (lx, lz) in region:
        xs.append((rx * 32 + lx) * 16)
        zs.append((rz * 32 + lz) * 16)
x0, x1 = min(xs), max(xs) + 15
z0, z1 = min(zs), max(zs) + 15
print("bounds", x0, x1, z0, z1)
img = top_image(tm, x0, z0, x1, z1, "全校总览 v11",
                f"X {x0}–{x1}，Z {z0}–{z1}｜红圈数字见下方图例", scale=1)
# draw numbered markers (scale=1, so 1px per block)
d = ImageDraw.Draw(img)
for (mx, mz, lab) in MARKERS:
    px, py = (mx - x0 + 0.5), (mz - z0 + 0.5)
    r = 13
    d.ellipse([px-r, py-r, px+r, py+r], fill=(220,30,30), outline=(255,255,255), width=3)
    d.text((px-5, py-9), lab, font=font(18, True), fill=(255,255,255))
# legend bar
w = img.width
extra_h = 200
bar = Image.new("RGB", (w, extra_h), (255,255,255))
db = ImageDraw.Draw(bar)
db.line([(0,0),(w,0)], fill=(180,180,180), width=2)
cols = [LEGEND[i::3] for i in range(3)]
for ci, col in enumerate(cols):
    y = 14
    for item in col:
        db.text((16 + ci*(w//3), y), item, font=font(21), fill=(20,20,20))
        y += 32
out = Image.new("RGB", (w, img.height+extra_h), (255,255,255))
out.paste(img, (0,0))
out.paste(bar, (0, img.height))
dest = OUT / "00_全校总览_俯视.png"
out.save(dest)
print("saved", dest, out.size)

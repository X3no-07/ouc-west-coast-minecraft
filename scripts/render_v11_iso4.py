#!/usr/bin/env python3
"""v11 four-direction iso renders (SE / SW / NW / NE) for main buildings.

Generalises render_v5.iso_image: viewer direction v=(vx,vz) is one of the
four diagonals. Screen x uses r=(vz,-vx), screen y uses depth=(a*vx+b*vz).
SE (1,1) and NW (-1,-1) reproduce render_v5's two orientations exactly;
SW (-1,1) and NE (1,-1) are the two new ones.
Usage: python3 render_v11_iso4.py [building_key ...]  (no args = all, small first)
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from PIL import Image, ImageDraw
from render_v5 import TopMaps, color_for, shade, add_label, Y_MIN, SKIP
from render_v11 import WORLD, OUT

DIRS = {
    "SE": (1, 1, "东南看"),
    "SW": (-1, 1, "西南看"),
    "NW": (-1, -1, "西北看"),
    "NE": (1, -1, "东北看"),
}

# (key, title, bbox) - bboxes copied from render_v5 JOBS / render_v11 JOBS
BUILDINGS = {
    "wanghai-canting": ("望海餐厅", (575, 290, 645, 360)),
    "tinghai-canting": ("听海餐厅", (1175, 285, 1240, 355)),
    "gongcheng-lou": ("工程楼拱门", (1005, 485, 1065, 525)),
    "nandamen": ("南大门", (1180, 968, 1265, 996)),
    "xuexi-zongheti": ("学习综合体", (1100, 645, 1270, 755)),
    "xinxi-lou": ("信息楼", (975, 485, 1110, 860)),
    "tinghaiyuan": ("听海苑宿舍群", (1170, 180, 1450, 370)),
}


def iso4(tm, x0, z0, x1, z1, title, subtitle, vx, vz, dir_label,
         overlays=None):
    """overlays: optional list of (x, y, z, block_name) cells whose
    west face must be drawn even though the column renderer cannot
    see them (recessed faces: the west portal's glass, frames and
    glass-hall band sit behind the tower face, so the column pass
    leaves a white void). Drawn only when the viewer is west
    (vx < 0: NW / SW), as west faces, shaded like the other
    west-facing sides (0.58)."""
    ty, tn = tm.area(x0, z0, x1, z1)
    nz, nx = ty.shape
    vols = {}

    def block_at(gx, y, gz):
        yy = y - Y_MIN
        if yy < 0 or yy >= 128:
            return None
        cx, cz = gx >> 4, gz >> 4
        key = (cx, cz)
        if key not in vols:
            vols[key] = tm.column_volume(cx, cz)
        vol = vols[key]
        if vol is None:
            return None
        names3d, solid3d = vol
        lx, lz = gx & 15, gz & 15
        if not solid3d[yy, lz, lx]:
            return None
        b = names3d[yy, lz, lx]
        if not b or b in SKIP:
            return None
        return b

    tw, th, vh = 14, 7, 7
    y_lo = int(ty[ty > -999].min()) if (ty > -999).any() else 0
    y_hi = int(ty.max())

    def scr(gx, gz, y):
        a, b = gx - x0, gz - z0
        return ((a * vz - b * vx) * tw // 2,
                (a * vx + b * vz) * th // 2 - (y - y_lo) * vh)

    order = sorted(((gx, gz) for gz in range(z0, z1 + 1) for gx in range(x0, x1 + 1)),
                   key=lambda p: ((p[0] - x0) * vx + (p[1] - z0) * vz, p[0]))
    # Canvas bounds over ALL four corners at both y_lo and y_hi:
    # the old two-corner formula clipped SW/NE views of wide buildings.
    _corners = [(x0, z0), (x1, z0), (x0, z1), (x1, z1)]
    xs = [scr(cx, cz, y)[0] for (cx, cz) in _corners for y in (y_lo, y_hi)]
    ys = [scr(cx, cz, y)[1] for (cx, cz) in _corners for y in (y_lo, y_hi)]
    W = max(xs) - min(xs) + tw + 80
    H = max(ys) - min(ys) + th + 120
    ox = -min(xs) + 40
    oy = -min(ys) + 60
    img = Image.new("RGB", (W, H), (232, 236, 240))
    d = ImageDraw.Draw(img)

    def top_at(gx, gz):
        if gx < x0 or gx > x1 or gz < z0 or gz > z1:
            return None
        v = ty[gz - z0, gx - x0]
        return None if v <= -999 else int(v)

    for (gx, gz) in order:
        top = top_at(gx, gz)
        if top is None:
            continue
        tname = tn[gz - z0, gx - x0]
        sx, sy = scr(gx, gz, top)
        sx += ox
        sy += oy

        def _h(nx, nz):
            v = top_at(nx, nz)
            return max(0, top - v) if v is not None else 0

        h_left = _h(gx, gz + vz)
        h_right = _h(gx + vx, gz)

        def draw_face(h, side):
            for dd in range(h):
                bname = block_at(gx, top - dd, gz)
                if bname is None:
                    continue
                c = shade(color_for(bname), 0.72 if side < 0 else 0.58)
                if side < 0:
                    d.polygon([(sx, sy + th // 2 + dd * vh),
                               (sx - tw // 2, sy + dd * vh),
                               (sx - tw // 2, sy + (dd + 1) * vh),
                               (sx, sy + th // 2 + (dd + 1) * vh)], fill=c)
                else:
                    d.polygon([(sx, sy + th // 2 + dd * vh),
                               (sx + tw // 2, sy + dd * vh),
                               (sx + tw // 2, sy + (dd + 1) * vh),
                               (sx, sy + th // 2 + (dd + 1) * vh)], fill=c)

        if h_left > 0:
            draw_face(h_left, -1)
        if h_right > 0:
            draw_face(h_right, +1)
        top_c = color_for(tname)
        d.polygon([(sx, sy - th // 2), (sx + tw // 2, sy),
                   (sx, sy + th // 2), (sx - tw // 2, sy)],
                  fill=top_c, outline=shade(top_c, 0.82))
    if overlays and vx < 0:
        # Recessed west faces (portal glass / frames / glass-hall
        # band): the column pass only draws a side when the neighbour
        # column is shorter, so faces hidden behind the tower face
        # never appear. Draw one west-facing rhombus per overlay
        # cell, same geometry as draw_face side>0 with dd=0, shaded
        # like the other west-facing sides (0.58). Drawn last: they
        # sit behind the tower face and only show through the portal
        # opening.
        for (ox_, oy_, oz_, bname) in overlays:
            sx, sy = scr(ox_, oz_, oy_)
            sx += ox
            sy += oy
            d.polygon(
                [(sx, sy + th // 2), (sx + tw // 2, sy),
                 (sx + tw // 2, sy + vh), (sx, sy + th // 2 + vh)],
                fill=shade(color_for(bname), 0.58))
    d.rectangle([0, 0, W - 1, H - 1], outline=(60, 60, 60), width=3)
    lines = [(title, 30, True),
             (subtitle, 22, False),
             (f"来源：v11 世界文件（OUC-West-Coast-v11.zip）｜斜视图（{dir_label}），方块渲染，可看立面",
              20, False),
             ("世界文件渲染图，非游戏内截图", 20, False)]
    return add_label(img, lines, 150)


def main():
    keys = sys.argv[1:] or ["wanghai-canting"]
    outdir = OUT / "iso4"
    outdir.mkdir(parents=True, exist_ok=True)
    tm = TopMaps(WORLD)
    for key in keys:
        title, (x0, z0, x1, z1) = BUILDINGS[key]
        for dname, (vx, vz, dlabel) in DIRS.items():
            img = iso4(tm, x0, z0, x1, z1, f"{title}（{dlabel}）",
                       f"X {x0}–{x1}，Z {z0}–{z1}｜v11", vx, vz, dlabel)
            fname = f"{key}_{dname}.png"
            img.save(outdir / fname)
            print("saved", fname, img.size, flush=True)


if __name__ == "__main__":
    main()

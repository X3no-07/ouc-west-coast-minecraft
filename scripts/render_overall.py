#!/usr/bin/env python3
"""Overall view: Learning Complex v12 + Xinxi North + Xinxi South
pasted together into a v11 test copy, verified, rendered top-down
and isometric.

VM local only. No PC copy, no import, no push.
Run: python3 render_overall.py
"""
import hashlib
import json
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from finish_world import World  # noqa: E402
from litematic import read_litematic  # noqa: E402
from PIL import ImageDraw  # noqa: E402
from render_v5 import TopMaps, font  # noqa: E402
from render_v11 import top_image  # noqa: E402
from render_v11_iso4 import iso4  # noqa: E402

SRC = HERE / "staging-v11" / "OUC-West-Coast-v11"
DST = HERE / "staging-overall" / "OUC-West-Coast-overall"
OUT = HERE / "v12-out"
AIR = {"minecraft:air", "minecraft:cave_air", "minecraft:void_air"}

LITEMATICS = [
    ("complex", "OUC-West-Coast-v12-Learning-Complex.litematic"),
    ("north", "OUC-West-Coast-v12-Xinxi-North.litematic"),
    ("south", "OUC-West-Coast-v12-Xinxi-South.litematic"),
]

# overall bounds: union of the three boxes + margin for plaza/roads
X0, Z0, X1, Z1 = 950, 500, 1360, 880

LABELS = [
    ("信息楼北楼", 1050, 568),
    ("信息楼南楼", 1035, 810),
    ("学习综合体", 1220, 709),
    ("浩海广场", 1300, 700),
]


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def boxes_overlap(a, b):
    (ax, ay, az), (asx, asy, asz) = a
    (bx, by, bz), (bsx, bsy, bsz) = b
    return (ax < bx + bsx and bx < ax + asx
            and ay < by + bsy and by < ay + asy
            and az < bz + bsz and bz < az + asz)


def main():
    t0 = time.time()
    OUT.mkdir(exist_ok=True)
    report = {"litematics": {}, "boxes": {}}

    # ---- 1. copy v11 test world ----
    if DST.exists():
        shutil.rmtree(DST)
    DST.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(SRC, DST)
    print("copied", SRC, "->", DST, flush=True)

    # ---- 2. read the three litematics; boxes must not overlap ----
    jobs = []
    for tag, fname in LITEMATICS:
        meta, regions = read_litematic(HERE / fname)
        assert len(regions) == 1, f"{tag}: expected 1 region"
        _rn, pos, size, _pal, blocks, _tes = regions[0]
        box = (tuple(pos), tuple(size))
        jobs.append((tag, fname, box, blocks))
        report["boxes"][tag] = {"origin": list(pos), "size": list(size),
                                "blocks": len(blocks)}
        print(f"[{tag}] {fname}: {len(blocks)} blocks, "
              f"box {pos} {size}", flush=True)
    for i in range(len(jobs)):
        for j in range(i + 1, len(jobs)):
            assert not boxes_overlap(jobs[i][2], jobs[j][2]), (
                f"boxes overlap: {jobs[i][0]} vs {jobs[j][0]}")
    print("boxes do not overlap", flush=True)

    # ---- 3. paste-All each box ----
    world = World(str(DST))
    for tag, _fn, box, blocks in jobs:
        (x0, y0, z0), (sx, sy, sz) = box
        cleared = 0
        for x in range(x0, x0 + sx):
            for y in range(y0, y0 + sy):
                for z in range(z0, z0 + sz):
                    if world.get_block(x, y, z) not in AIR:
                        world.set_block(x, y, z, "minecraft:air")
                        cleared += 1
        for (x, y, z), b in blocks.items():
            world.set_block(x, y, z, b)
        report["litematics"][tag] = {"cleared": cleared,
                                     "applied": len(blocks)}
        print(f"[{tag}] cleared {cleared}, applied {len(blocks)}",
              flush=True)
    changed = world.flush()
    print("cells changed:", changed, flush=True)
    report["cells_changed"] = changed

    # ---- 4. verify: re-read; per box wrong/leftover; outside unchanged ----
    w2 = World(str(DST))
    for tag, _fn, box, blocks in jobs:
        (x0, y0, z0), (sx, sy, sz) = box
        wrong = {}
        for (x, y, z), b in blocks.items():
            got = w2.get_block_state(x, y, z)
            if got != b:
                wrong[(x, y, z)] = (b, got)
        leftover = 0
        for x in range(x0, x0 + sx):
            for y in range(y0, y0 + sy):
                for z in range(z0, z0 + sz):
                    if (x, y, z) not in blocks:
                        got = w2.get_block(x, y, z)
                        if got not in AIR and got is not None:
                            leftover += 1
        report["litematics"][tag]["wrong_after_apply"] = len(wrong)
        report["litematics"][tag]["leftover_in_box"] = leftover
        print(f"[{tag}] wrong={len(wrong)} leftover={leftover}", flush=True)

    # outside-box check: region files not intersecting any box must be
    # byte-identical to the v11 originals.
    affected_regions = set()
    for _tag, _fn, box, _b in jobs:
        (x0, y0, z0), (sx, sy, sz) = box
        cx0, cx1 = x0 >> 4, (x0 + sx - 1) >> 4
        cz0, cz1 = z0 >> 4, (z0 + sz - 1) >> 4
        for rx in range(cx0 // 32, cx1 // 32 + 1):
            for rz in range(cz0 // 32, cz1 // 32 + 1):
                affected_regions.add(f"r.{rx}.{rz}.mca")
    src_reg = SRC / "region"
    dst_reg = DST / "region"
    outside_diff = []
    for rf in sorted(src_reg.glob("r.*.*.mca")):
        if rf.name in affected_regions:
            continue
        if _sha(rf) != _sha(dst_reg / rf.name):
            outside_diff.append(rf.name)
    extra = sorted(p.name for p in dst_reg.glob("r.*.*.mca")
                   if p.name not in {q.name for q in src_reg.glob("*")})
    report["affected_region_files"] = sorted(affected_regions)
    report["outside_region_files_changed"] = outside_diff
    report["extra_region_files"] = extra
    print("affected region files:", sorted(affected_regions), flush=True)
    print("outside region files changed:", outside_diff, flush=True)
    print("extra region files:", extra, flush=True)

    # ---- 5. renders ----
    tm = TopMaps(DST)
    scale = 2
    img = top_image(tm, X0, Z0, X1, Z1, "三栋楼整体俯视：学习综合体 v12＋信息楼北楼＋信息楼南楼",
                    f"X {X0}–{X1}，Z {Z0}–{Z1}｜v11 底图＋三个 v12 投影贴合", scale=scale)
    d = ImageDraw.Draw(img)
    for name, mx, mz in LABELS:
        px, py = (mx - X0) * scale, (mz - Z0) * scale
        f = font(24, True)
        # white halo then dark text
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-2, -2),
                       (2, 2), (-2, 2), (2, -2)):
            d.text((px + dx, py + dy), name, font=f, fill=(255, 255, 255))
        d.text((px, py), name, font=f, fill=(20, 20, 20))
    top_path = OUT / "overall_topdown.png"
    img.save(top_path)
    print("saved", top_path, img.size, flush=True)

    img2 = iso4(tm, X0, Z0, X1, Z1, "三栋楼整体等轴：学习综合体 v12＋信息楼北楼＋信息楼南楼",
                f"X {X0}–{X1}，Z {Z0}–{Z1}｜v11 底图＋三个 v12 投影贴合",
                -1, 1, "西南看")
    iso_path = OUT / "overall_iso_SW.png"
    img2.save(iso_path)
    print("saved", iso_path, img2.size, flush=True)

    report["renders"] = {"topdown": str(top_path), "iso_sw": str(iso_path)}
    report["elapsed_s"] = round(time.time() - t0, 1)
    (OUT / "v12-overall-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print("report:", OUT / "v12-overall-report.json", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

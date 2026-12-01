#!/usr/bin/env python3
"""Re-render after the gap fill: gap close-ups + overall view.

Builds a fresh test world (v11 copy -> paste the three building
projections -> paste the gap projection LAST, all paste-All),
verifies file==world per box and that no region file outside the
four boxes changed, then renders (overwriting the current-state
files in v12-out/):
  gap_topdown.png / gap_iso_SW.png / gap_iso_NE.png
      same framing as the gap investigation (x950-1160, z500-880),
      tags updated to the filled gap.
  overall_topdown.png / overall_iso_SW.png
      same framing as render_overall.py (x950-1360, z500-880).

VM local only. No PC copy, no import, no push.
Run: python3 render_gap_overall.py
"""
import hashlib
import json
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from design_gap import REGIONS  # noqa: E402
from design_xinxi import BOX_N, BOX_S, V12_BOX  # noqa: E402
from finish_world import World  # noqa: E402
from litematic import read_litematic  # noqa: E402
from PIL import ImageDraw  # noqa: E402
from render_v5 import TopMaps, font  # noqa: E402
from render_v11 import top_image  # noqa: E402
from render_v11_iso4 import iso4  # noqa: E402

SRC = HERE / "staging-v11" / "OUC-West-Coast-v11"
DST = HERE / "staging-gap-test" / "OUC-West-Coast-gap-test"
OUT = HERE / "v12-out"
AIR = {"minecraft:air", "minecraft:cave_air", "minecraft:void_air"}

BUILDINGS = [
    ("complex", "OUC-West-Coast-v12-Learning-Complex.litematic", V12_BOX),
    ("north", "OUC-West-Coast-v12-Xinxi-North.litematic", BOX_N),
    ("south", "OUC-West-Coast-v12-Xinxi-South.litematic", BOX_S),
]
GAP_FILE = HERE / "OUC-West-Coast-v12-Gap.litematic"

GAP_X0, GAP_Z0, GAP_X1, GAP_Z1 = 950, 500, 1160, 880
OV_X0, OV_Z0, OV_X1, OV_Z1 = 950, 500, 1360, 880

OV_LABELS = [
    ("信息楼北楼", 1050, 568),
    ("信息楼南楼", 1035, 810),
    ("学习综合体", 1220, 709),
    ("浩海广场", 1300, 700),
    ("行车道＋草坪", 1087, 745),
]


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _paste(world, path, boxes):
    """Paste-All for a (possibly multi-region) file. boxes:
    {region_name: (origin, size)}. Returns merged cells."""
    meta, regions = read_litematic(path)
    merged = {}
    for rname, pos, size, _pal, blocks, _tes in regions:
        (x0, y0, z0), (sx, sy, sz) = boxes[rname]
        assert tuple(pos) == (x0, y0, z0) and tuple(size) == (sx, sy, sz), (
            f"{path.name}: region {rname} does not match box")
        cleared = 0
        for x in range(x0, x0 + sx):
            for y in range(y0, y0 + sy):
                for z in range(z0, z0 + sz):
                    if world.get_block(x, y, z) not in AIR:
                        world.set_block(x, y, z, "minecraft:air")
                        cleared += 1
        for (x, y, z), b in blocks.items():
            world.set_block(x, y, z, b)
        merged.update(blocks)
        print(f"[{rname}] cleared {cleared}, applied {len(blocks)}",
              flush=True)
    return merged


def _in_gap_regions(pos):
    x, y, z = pos
    for (x0, y0, z0), (sx, sy, sz) in REGIONS.values():
        if x0 <= x < x0 + sx and y0 <= y < y0 + sy and z0 <= z < z0 + sz:
            return True
    return False


def _verify(w2, boxes, building_merged, gap_merged):
    """Expected final state: building cells, overwritten by the gap
    file, minus building cells inside the gap regions that the gap
    file does not contain (the gap paste cleared them -- the 13
    blue cells it deliberately deleted). Compare that against the
    world, and check no leftover non-air cell sits in any box that
    the expected state does not contain."""
    expected = dict(building_merged)
    for pos in list(expected):
        if _in_gap_regions(pos) and pos not in gap_merged:
            del expected[pos]
    expected.update(gap_merged)
    wrong = {}
    for (x, y, z), b in expected.items():
        got = w2.get_block_state(x, y, z)
        if got != b:
            wrong[(x, y, z)] = (b, got)
    leftover = 0
    for _rn, ((x0, y0, z0), (sx, sy, sz)) in boxes.items():
        for x in range(x0, x0 + sx):
            for y in range(y0, y0 + sy):
                for z in range(z0, z0 + sz):
                    if (x, y, z) not in expected:
                        got = w2.get_block(x, y, z)
                        if got not in AIR and got is not None:
                            leftover += 1
    return wrong, leftover, len(expected)


def main():
    t0 = time.time()
    OUT.mkdir(exist_ok=True)
    if DST.exists():
        shutil.rmtree(DST)
    DST.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(SRC, DST)
    print("copied", SRC, "->", DST, flush=True)

    world = World(str(DST))
    all_boxes = {}
    building_merged = {}
    for tag, fname, box in BUILDINGS:
        _m, rgs = read_litematic(HERE / fname)
        assert len(rgs) == 1, f"{tag}: expected 1 region"
        merged = _paste(world, HERE / fname, {rgs[0][0]: box})
        all_boxes.update({rgs[0][0]: box})
        building_merged.update(merged)
    gap_merged = _paste(world, GAP_FILE, REGIONS)
    all_boxes.update(REGIONS)
    changed = world.flush()
    print("cells changed:", changed, flush=True)

    # verify + outside-box region files unchanged
    w2 = World(str(DST))
    wrong, leftover, n_expected = _verify(
        w2, all_boxes, building_merged, gap_merged)
    print(f"verify: expected {n_expected} cells, wrong {len(wrong)}, "
          f"leftover {leftover}", flush=True)
    affected = set()
    for _rn, ((x0, y0, z0), (sx, sy, sz)) in all_boxes.items():
        cx0, cx1 = x0 >> 4, (x0 + sx - 1) >> 4
        cz0, cz1 = z0 >> 4, (z0 + sz - 1) >> 4
        for rx in range(cx0 // 32, cx1 // 32 + 1):
            for rz in range(cz0 // 32, cz1 // 32 + 1):
                affected.add(f"r.{rx}.{rz}.mca")
    src_reg = SRC / "region"
    dst_reg = DST / "region"
    outside_diff = [rf.name for rf in sorted(src_reg.glob("r.*.*.mca"))
                    if rf.name not in affected
                    and _sha(rf) != _sha(dst_reg / rf.name)]
    print("affected region files:", sorted(affected), flush=True)
    print("outside region files changed:", outside_diff, flush=True)
    assert not wrong and leftover == 0 and not outside_diff

    # ---- renders ----
    tm = TopMaps(DST)
    report = {"verify": {"wrong": len(wrong), "leftover": leftover,
                         "outside_region_files_changed": outside_diff,
                         "cells_changed": changed},
              "renders": {}}

    # gap topdown (scale 3, same framing as the investigation)
    scale = 3
    img = top_image(tm, GAP_X0, GAP_Z0, GAP_X1, GAP_Z1,
                    "缝隙特写（俯视）：综合体与信息楼北楼/南楼之间——已补",
                    f"X {GAP_X0}–{GAP_X1}，Z {GAP_Z0}–{GAP_Z1}｜红线为三条边界",
                    scale=scale)
    d = ImageDraw.Draw(img)

    def vline(x, z0, z1, color=(220, 0, 0), width=3):
        px = (x - GAP_X0) * scale
        d.line([(px, (z0 - GAP_Z0) * scale),
                (px, (z1 - GAP_Z0) * scale)], fill=color, width=width)

    def tag(text, x, z, color=(220, 0, 0)):
        f = font(20, True)
        px, py = (x - GAP_X0) * scale + 6, (z - GAP_Z0) * scale + 4
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            d.text((px + dx, py + dy), text, font=f, fill=(255, 255, 255))
        d.text((px, py), text, font=f, fill=color)

    vline(1070, 775, 853)            # south building east face
    vline(1097, 539, 612)            # north building east face
    vline(1100, 500, 880, color=(255, 120, 0))  # complex box west edge
    vline(1157, 660, 740, color=(255, 120, 0))  # complex tower west face
    tag("南楼东边 x1070", 1072, 800)
    tag("北楼东边 x1097", 1040, 545)
    tag("盒子边 x1100", 1015, 620)
    tag("塔西面 x1157", 1015, 700)
    tag("行车道 x1084–1090＋行道树", 1015, 830)
    tag("草坪＋岗亭", 1005, 690)
    tag("蓝十字已清，中段已找平 y-47", 1005, 660)
    p = OUT / "gap_topdown.png"
    img.save(p)
    report["renders"]["gap_topdown"] = str(p)
    print("saved", p, img.size, flush=True)

    img2 = iso4(tm, GAP_X0, GAP_Z0, GAP_X1, GAP_Z1,
                "缝隙特写（等轴）：综合体与信息楼北楼/南楼之间——已补",
                f"X {GAP_X0}–{GAP_X1}，Z {GAP_Z0}–{GAP_Z1}｜西南看",
                -1, 1, "西南看")
    p = OUT / "gap_iso_SW.png"
    img2.save(p)
    report["renders"]["gap_iso_SW"] = str(p)
    print("saved", p, img2.size, flush=True)

    img3 = iso4(tm, GAP_X0, GAP_Z0, GAP_X1, GAP_Z1,
                "缝隙特写（等轴）：综合体与信息楼北楼/南楼之间——已补",
                f"X {GAP_X0}–{GAP_X1}，Z {GAP_Z0}–{GAP_Z1}｜东北看",
                1, -1, "东北看")
    p = OUT / "gap_iso_NE.png"
    img3.save(p)
    report["renders"]["gap_iso_NE"] = str(p)
    print("saved", p, img3.size, flush=True)

    # overall topdown + iso SW (same framing as render_overall.py)
    scale = 2
    img = top_image(tm, OV_X0, OV_Z0, OV_X1, OV_Z1,
                    "三栋楼＋缝隙整体俯视：学习综合体 v12＋信息楼北楼＋信息楼南楼＋缝已补",
                    f"X {OV_X0}–{OV_X1}，Z {OV_Z0}–{OV_Z1}｜v11 底图＋三个 v12 投影＋缝投影贴合",
                    scale=scale)
    d = ImageDraw.Draw(img)
    for name, mx, mz in OV_LABELS:
        px, py = (mx - OV_X0) * scale, (mz - OV_Z0) * scale
        f = font(24, True)
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-2, -2),
                       (2, 2), (-2, 2), (2, -2)):
            d.text((px + dx, py + dy), name, font=f, fill=(255, 255, 255))
        d.text((px, py), name, font=f, fill=(20, 20, 20))
    p = OUT / "overall_topdown.png"
    img.save(p)
    report["renders"]["overall_topdown"] = str(p)
    print("saved", p, img.size, flush=True)

    img2 = iso4(tm, OV_X0, OV_Z0, OV_X1, OV_Z1,
                "三栋楼＋缝隙整体等轴：学习综合体 v12＋信息楼北楼＋信息楼南楼＋缝已补",
                f"X {OV_X0}–{OV_X1}，Z {OV_Z0}–{OV_Z1}｜v11 底图＋三个 v12 投影＋缝投影贴合",
                -1, 1, "西南看")
    p = OUT / "overall_iso_SW.png"
    img2.save(p)
    report["renders"]["overall_iso_SW"] = str(p)
    print("saved", p, img2.size, flush=True)

    report["elapsed_s"] = round(time.time() - t0, 1)
    (OUT / "v12-gap-render-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print("report:", OUT / "v12-gap-render-report.json", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

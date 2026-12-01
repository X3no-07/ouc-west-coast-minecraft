#!/usr/bin/env python3
"""Gap fill checklist -- v12.

Builds a test world (v11 copy -> paste the three building
projections -> paste the gap projection LAST, all paste-All) and
verifies:
  A. the three buildings' above-ground cells (y >= -46) are
     unchanged by the gap paste, except the blue-cross cells the
     gap deliberately replaced/removed in the ground layer;
  B. every gap-file cell matches the world (0 wrong);
  C. every gap-region cell not in the gap file is air (0 leftover);
  D. a point checklist over the new elements (road, every tree,
     lawns, lamps, booth, shrubs, blue gone, levelling) -- point
     count follows the actual elements, not padded to 1000;
  E. file level: the gap file carries the south building's 7 sign
     TileEntities identical to the south file.

The three buildings' own 1000-point checks are NOT re-run (user
instruction). The 1-block step at x1100, z620-680 (complex-box
side stays y-46) is verified separately and recorded as left, not
as a checklist point (it lies inside the v12 box).

Run: python3 check_gap.py
Writes v12-out/v12-gap-check.json and .md; exit 0 only on all-pass.
"""
import json
import shutil
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from design_gap import (  # noqa: E402
    BOOTH, BOOTH_APRON, LAMPS, LAWNS, NORTH_LAWN, REGIONS,
    ROAD_DASH_X, ROAD_X0, ROAD_X1, ROAD_Z0, ROAD_Z1,
    TREES_CENTRAL, TREES_EAST, TREES_GAPNORTH, TREES_NORTH,
    TREES_WEST, V12_BOX, _clear_above, _ground_top)
from design_xinxi import BOX_N, BOX_S  # noqa: E402
from finish_world import World  # noqa: E402
from litematic import read_litematic  # noqa: E402
from anvil import find  # noqa: E402

SRC = HERE / "staging-v11" / "OUC-West-Coast-v11"
DST = HERE / "staging-gap-test" / "OUC-West-Coast-gap-test"
COMPLEX_FILE = HERE / "OUC-West-Coast-v12-Learning-Complex.litematic"
NORTH_FILE = HERE / "OUC-West-Coast-v12-Xinxi-North.litematic"
SOUTH_FILE = HERE / "OUC-West-Coast-v12-Xinxi-South.litematic"
GAP_FILE = HERE / "OUC-West-Coast-v12-Gap.litematic"
OUT = HERE / "v12-out"
AIR = {"minecraft:air", "minecraft:cave_air", "minecraft:void_air"}
SIGN = "minecraft:oak_wall_sign"

POINTS = []


def _in_v12(x, y, z):
    (x0, y0, z0), (sx, sy, sz) = V12_BOX
    return (x0 <= x < x0 + sx and y0 <= y < y0 + sy
            and z0 <= z < z0 + sz)


def add(cat, sub, x, y, z, kind, expected, basis, note):
    assert not _in_v12(x, y, z), (
        f"point inside the v12 box (forbidden): {(x, y, z)}")
    POINTS.append({"id": len(POINTS) + 1, "cat": cat, "sub": sub,
                   "x": x, "y": y, "z": z, "kind": kind,
                   "expected": expected, "basis": basis, "note": note})


def build_points(w11):
    """Points from the design constants. w11: the unmodified v11
    world (for GapNorth ground levels)."""
    # --- road (aerial-08) ---
    for z in range(620, ROAD_Z1 + 1, 24):
        add("road", "carriageway", ROAD_X0, -47, z, "eq",
            "minecraft:gray_concrete", "aerial-08",
            "carriageway west edge, grey")
        add("road", "carriageway", ROAD_X1, -47, z, "eq",
            "minecraft:gray_concrete", "aerial-08",
            "carriageway east edge, grey")
        add("road", "centre-line", ROAD_DASH_X, -47, z, "eq",
            "minecraft:white_concrete", "aerial-08",
            "centre dash on")
    for z in range(623, ROAD_Z1 + 1, 24):
        add("road", "centre-line", ROAD_DASH_X, -47, z, "eq",
            "minecraft:gray_concrete", "aerial-08",
            "centre dash off")
    # --- lawns (aerial-08/06) ---
    for (x0, x1, z0, z1) in LAWNS:
        xs = [x0 + (x1 - x0) // 4, (x0 + x1) // 2,
              x1 - (x1 - x0) // 4]
        zs = [z0 + (z1 - z0) // 4, (z0 + z1) // 2,
              z1 - (z1 - z0) // 4]
        for x in xs:
            for z in zs:
                # skip the booth apron and tree planters
                if (BOOTH_APRON[0] <= x <= BOOTH_APRON[1]
                        and BOOTH_APRON[2] <= z <= BOOTH_APRON[3]):
                    continue
                if (x, z) in (TREES_EAST + TREES_WEST + TREES_CENTRAL
                              + TREES_NORTH):
                    continue
                add("lawn", "main", x, -47, z, "eq",
                    "minecraft:grass_block", "aerial-08",
                    "lawn grass at y-47")
    x0, x1, z0, z1 = NORTH_LAWN
    for (x, z) in [(1110, 595), (1120, 605), (1135, 595),
                   (1145, 605), (1125, 600), (1140, 600)]:
        if (x, z) in TREES_GAPNORTH:
            continue
        col = _base_dict(w11, x, z)
        gy = _ground_top(col, x, z)
        if gy is None or not _clear_above(col, x, z, gy):
            continue  # the design skipped this column too
        add("lawn", "north", x, gy, z, "eq",
            "minecraft:grass_block", "aerial-06",
            "GapNorth lawn grass (local ground level)")
    # --- trees (aerial-08/06, photo-01) ---
    for (tx, tz) in TREES_EAST + TREES_WEST + TREES_CENTRAL + TREES_NORTH:
        add("tree", "roadside/central", tx, -47, tz, "eq",
            "minecraft:dirt", "aerial-08", "planter dirt at y-47")
        add("tree", "roadside/central", tx, -45, tz, "eq",
            "minecraft:oak_log", "aerial-08", "trunk")
        add("tree", "roadside/central", tx, -43, tz, "eq",
            "minecraft:oak_leaves", "aerial-08", "crown centre")
    for (tx, tz) in TREES_GAPNORTH:
        gy = _gapnorth_gy(w11, tx, tz)
        add("tree", "north", tx, gy, tz, "eq",
            "minecraft:dirt", "aerial-06", "planter dirt (local gy)")
        add("tree", "north", tx, gy + 2, tz, "eq",
            "minecraft:oak_log", "aerial-06", "trunk")
        add("tree", "north", tx, gy + 4, tz, "eq",
            "minecraft:oak_leaves", "aerial-06", "crown centre")
    # --- lamps (aerial-06) ---
    for (lx, lz) in LAMPS:
        bx = lx + 1 if lx < ROAD_DASH_X else lx - 1
        add("lamp", "roadside", lx, -43, lz, "eq",
            "minecraft:gray_concrete", "aerial-06", "post")
        add("lamp", "roadside", lx, -38, lz, "eq",
            "minecraft:smooth_stone_slab", "aerial-06", "disc head")
        add("lamp", "roadside", bx, -42, lz, "eq",
            "minecraft:blue_concrete", "aerial-06",
            "blue banner toward the road")
    # --- guard booth (photo-01) ---
    b = BOOTH
    add("booth", "structure", 1074, -43, 801, "eq",
        "minecraft:blue_concrete", "photo-01", "flat blue roof")
    add("booth", "structure", 1073, -45, 800, "eq",
        "minecraft:gray_concrete", "photo-01", "grey wall corner")
    add("booth", "structure", 1075, -44, 802, "eq",
        "minecraft:gray_concrete", "photo-01", "grey wall")
    add("booth", "windows", 1075, -45, 801, "eq",
        "minecraft:light_blue_stained_glass", "photo-01",
        "east window")
    add("booth", "windows", 1073, -45, 801, "eq",
        "minecraft:light_blue_stained_glass", "photo-01",
        "west window")
    add("booth", "door", 1074, -46, 802, "air", None, "photo-01",
        "door opening (south face)")
    add("booth", "door", 1074, -45, 802, "air", None, "photo-01",
        "door opening, upper")
    add("booth", "interior", 1074, -46, 801, "air", None, "photo-01",
        "hollow interior")
    add("booth", "apron", 1072, -47, 799, "eq",
        "minecraft:white_concrete", "photo-01", "white apron")
    add("booth", "apron", 1076, -47, 803, "eq",
        "minecraft:white_concrete", "photo-01", "white apron")
    # --- shrubs (photo-01) ---
    for (sx, sz) in [(1078, 639), (1076, 639), (1094, 633),
                     (1096, 643), (1023, 700), (1037, 701),
                     (1072, 799), (1076, 803)]:
        add("shrub", "beds", sx, -46, sz, "eq",
            "minecraft:oak_leaves", "photo-01", "shrub at tree base")
    # --- blue cross gone (aerial-08/06: no blue in the photos) ---
    for (x, z) in [(1042, 640), (1042, 700), (1042, 770),
                   (1041, 560), (1043, 600), (1050, 689),
                   (1010, 689), (1080, 689)]:
        add("blue", "cross-gone", x, -46, z, "neq",
            "minecraft:blue_concrete", "aerial-08",
            "cross cell is no longer blue")
    add("blue", "courtyard", 1042, -45, 570, "eq",
        "minecraft:stone_bricks", "aerial-08",
        "courtyard floor restored to stone bricks")
    add("blue", "courtyard", 1041, -45, 589, "eq",
        "minecraft:stone_bricks", "aerial-08",
        "courtyard floor restored to stone bricks")
    add("blue", "courtyard", 1041, -44, 560, "air", None,
        "aerial-08", "stray blue above the courtyard floor removed")
    # --- levelling (aerial-06/08: plaza flush with the complex) ---
    for (x, z) in [(1005, 630), (1010, 750), (1060, 630),
                   (1050, 750), (1005, 660), (1060, 740)]:
        add("level", "zone-B", x, -47, z, "eq",
            "minecraft:white_concrete", "aerial-06",
            "levelled to y-47 white paving")
        add("level", "zone-B", x, -46, z, "air", None, "aerial-06",
            "nothing left above y-47")
    # --- south building gold signs (south file, untouched) ---
    # S_SIGN_Y0 is the TOP of the stack (-40); the 7 signs run
    # down to y-46 (top-to-bottom: 信息楼（南楼）).
    for y in range(-46, -39):
        add("sign", "south-gold", 1025, y, 775, "eq", SIGN,
            "south-file", "gold-character sign block kept")
    return POINTS


def _base_dict(world, x, z):
    """One column of the v11 world as a base dict (full height,
    air dropped) -- mirrors what the builder sees."""
    out = {}
    for y in range(-50, -7):
        b = world.get_block_state(x, y, z)
        if b and b != "minecraft:air":
            out[(x, y, z)] = b
    return out


def _gapnorth_gy(w11, tx, tz):
    col = _base_dict(w11, tx, tz)
    gy = _ground_top(col, tx, tz)
    assert gy is not None, f"no ground under GapNorth tree {(tx, tz)}"
    return gy


def evaluate(world, points):
    out = []
    n_pass = 0
    for p in points:
        x, y, z, kind = p["x"], p["y"], p["z"], p["kind"]
        exp = p["expected"]
        if kind == "eq":
            got = world.get_block(x, y, z)
            ok = got == exp
        elif kind == "air":
            got = world.get_block(x, y, z)
            ok = got in AIR or got is None
        elif kind == "neq":
            got = world.get_block(x, y, z)
            ok = got != exp
        else:
            raise ValueError(f"unknown kind {kind}")
        r = dict(p)
        r["got"] = got
        r["pass"] = bool(ok)
        out.append(r)
        n_pass += bool(ok)
    return out, n_pass


def _apply_litematic(world, path, boxes):
    """Paste-All simulation for a (possibly multi-region) file.
    boxes: {region_name: (origin, size)}. Returns per-region
    (wrong, leftover) counts and the merged file cells."""
    meta, regions = read_litematic(path)
    merged = {}
    for rname, pos, size, _pal, blocks, _tes in regions:
        (x0, y0, z0), (sx, sy, sz) = boxes[rname]
        assert tuple(pos) == (x0, y0, z0) and tuple(size) == (sx, sy, sz), (
            f"{path.name}: region {rname} does not match box")
        for x in range(x0, x0 + sx):
            for y in range(y0, y0 + sy):
                for z in range(z0, z0 + sz):
                    if world.get_block(x, y, z) not in AIR:
                        world.set_block(x, y, z, "minecraft:air")
        for (x, y, z), b in blocks.items():
            world.set_block(x, y, z, b)
        merged.update(blocks)
    world.flush()
    return merged


def _verify_file_world(path, boxes, merged):
    """Re-read the world and compare against the merged file cells
    (0 wrong) and check no leftover non-air cell sits in any region
    that the file does not contain (0 leftover)."""
    w2 = World(str(DST))
    wrong = {}
    for (x, y, z), b in merged.items():
        got = w2.get_block_state(x, y, z)
        if got != b:
            wrong[(x, y, z)] = (b, got)
    leftover = []
    leftover_count = 0
    for rname, ((x0, y0, z0), (sx, sy, sz)) in boxes.items():
        for x in range(x0, x0 + sx):
            for y in range(y0, y0 + sy):
                for z in range(z0, z0 + sz):
                    if (x, y, z) not in merged:
                        got = w2.get_block(x, y, z)
                        if got not in AIR and got is not None:
                            leftover_count += 1
                            if len(leftover) < 10:
                                leftover.append(((x, y, z), got))
    return w2, wrong, leftover_count, leftover


def main():
    t0 = time.time()
    OUT.mkdir(exist_ok=True)
    w11 = World(str(SRC))
    points = build_points(w11)
    print(f"checklist points: {len(points)}")

    # file-level guard: no gap cell inside the v12 box.
    _m, gap_regions = read_litematic(GAP_FILE)
    for _rn, _pos, _sz, _pal, blocks, _tes in gap_regions:
        for (x, y, z) in blocks:
            assert not _in_v12(x, y, z), (
                f"gap file: cell {(x, y, z)} inside the v12 box!")
    print("guard: gap file contains zero cells inside the v12 box")

    # file-level: sign TileEntities identical to the south file.
    def _tes(path):
        _m, rgs = read_litematic(path)
        out = []
        for _rn, _pos, _sz, _pal, _b, te_list in rgs:
            out.extend(te_list)
        return sorted(out, key=lambda te: (find(te, "x")[1],
                                           find(te, "y")[1],
                                           find(te, "z")[1]))
    gap_tes = _tes(GAP_FILE)
    south_tes = _tes(SOUTH_FILE)
    te_ok = (len(gap_tes) == 7 and len(south_tes) == 7
             and all(str(a) == str(b)
                     for a, b in zip(gap_tes, south_tes)))
    print(f"sign TEs: gap {len(gap_tes)}, south {len(south_tes)}, "
          f"identical={te_ok}")

    # test world: v11 -> 3 buildings -> gap last
    if DST.exists():
        shutil.rmtree(DST)
    DST.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(SRC, DST)
    world = World(str(DST))
    building_cells = {}  # pos -> state, from the 3 building files
    for path, box in ((COMPLEX_FILE, V12_BOX), (NORTH_FILE, BOX_N),
                      (SOUTH_FILE, BOX_S)):
        _m, rgs = read_litematic(path)
        assert len(rgs) == 1, f"{path.name}: expected 1 region"
        merged_b = _apply_litematic(world, path, {rgs[0][0]: box})
        building_cells.update(merged_b)
    gap_merged = _apply_litematic(world, GAP_FILE, REGIONS)
    w2, wrong, leftover_count, leftover = _verify_file_world(
        GAP_FILE, REGIONS, gap_merged)
    print(f"gap file==world: wrong {len(wrong)}, "
          f"leftover {leftover_count}")

    # A. buildings unchanged above ground (y >= -46), except the
    #    blue cells the gap deliberately replaced/removed.
    above = {p: b for p, b in building_cells.items() if p[1] >= -46}
    mismatches = {}
    allowed_blue = {}
    for p, b in above.items():
        got = w2.get_block_state(*p)
        if got != b:
            if b.split("[")[0] == "minecraft:blue_concrete" and (
                    gap_merged.get(p, "").split("[")[0]
                    != "minecraft:blue_concrete"):
                allowed_blue[p] = (b, got)
            else:
                mismatches[p] = (b, got)
    print(f"buildings above-ground: compared {len(above)}, "
          f"mismatches {len(mismatches)}, allowed blue replacements "
          f"{len(allowed_blue)}")

    # D. point checklist
    results, n_pass = evaluate(w2, points)
    fails = [r for r in results if not r["pass"]]
    print(f"checklist: {n_pass}/{len(points)} passed")
    for r in fails[:25]:
        print(f"  FAIL #{r['id']} {r['cat']}/{r['sub']} "
              f"({r['x']},{r['y']},{r['z']}) kind={r['kind']} "
              f"expected={r['expected']} got={r['got']} basis={r['basis']}"
              f" -- {r['note']}")

    # recorded-as-left: the 1-block step at x1100, z620-680
    # (complex-box side stays y-46; the gap must not touch it).
    step_complex = w2.get_block(1100, -46, 640)
    step_gap = w2.get_block(1099, -47, 640)
    step_top = w2.top_solid(1100, 640, y_top=-5, y_bottom=-60)
    print(f"step recorded: complex side (1100,-46,640)={step_complex}, "
          f"gap side (1099,-47,640)={step_gap}, top at x1100={step_top}")

    by_cat = {}
    for r in results:
        c = by_cat.setdefault(r["cat"], [0, 0])
        c[1] += 1
        c[0] += r["pass"]
    all_ok = (te_ok and not wrong and leftover_count == 0
              and not mismatches and n_pass == len(points))
    report = {
        "gap_file": str(GAP_FILE),
        "checklist_passed": n_pass,
        "checklist_total": len(points),
        "by_category": {k: {"passed": v[0], "total": v[1]}
                        for k, v in sorted(by_cat.items())},
        "sign_tile_entities_identical": te_ok,
        "gap_file_world_wrong": len(wrong),
        "gap_region_leftover": leftover_count,
        "wrong_sample": {f"{k}": v for k, v in list(wrong.items())[:5]},
        "leftover_sample": [[list(c), b] for c, b in leftover[:5]],
        "buildings_above_ground_compared": len(above),
        "buildings_mismatches": len(mismatches),
        "buildings_allowed_blue_replacements": len(allowed_blue),
        "mismatch_sample": {f"{k}": v
                            for k, v in list(mismatches.items())[:5]},
        "allowed_blue_sample": {f"{k}": v
                                for k, v in list(allowed_blue.items())[:5]},
        "step_left_recorded": {
            "complex_side_1100_-46_640": step_complex,
            "gap_side_1099_-47_640": step_gap,
            "top_at_x1100_z640": str(step_top),
        },
        "failures": fails,
        "points": results,
        "seconds": round(time.time() - t0, 1),
        "all_ok": all_ok,
    }
    (OUT / "v12-gap-check.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2))
    lines = ["# 缝隙填补校验 v12-gap-check",
             "",
             f"- 检查点：{n_pass}/{len(points)} 通过",
             f"- 标志牌 TileEntity 与南楼文件一致：{te_ok}",
             f"- 缝文件 == 世界：错格 {len(wrong)}，残留 {leftover_count}",
             f"- 三栋楼地上（y>=-46）比对：共 {len(above)} 格，"
             f"不一致 {len(mismatches)}，其中蓝十字替换 "
             f"{len(allowed_blue)} 格",
             f"- x1100 台阶仍留着：综合体侧 (1100,-46,640)="
             f"{step_complex}，缝侧 (1099,-47,640)={step_gap}",
             "",
             "## 按类",
             ""]
    for k, v in sorted(by_cat.items()):
        lines.append(f"- {k}：{v[0]}/{v[1]}")
    if fails:
        lines += ["", "## 失败", ""]
        for r in fails:
            lines.append(f"- #{r['id']} {r['cat']}/{r['sub']} "
                         f"({r['x']},{r['y']},{r['z']}) 期望 "
                         f"{r['expected']} 实际 {r['got']} —— {r['note']}")
    (OUT / "v12-gap-check.md").write_text("\n".join(lines) + "\n",
                                           encoding="utf-8")
    print("ALL OK" if all_ok else "FAILED")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

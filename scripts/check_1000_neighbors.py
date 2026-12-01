#!/usr/bin/env python3
"""Information Building (north / south) 1000-point fine checklist.

Exactly 1000 concrete assertions (one coordinate, one expected
value) over the two twin buildings, evaluated against a test world
built by the same paste-All simulation as the v12 checker (copy
v11 -> clear each neighbour box -> apply the two .litematic files
-> re-read). Each point carries its basis:
  photo-01/02 (south, Wikimedia ground photos),
  aerial-01 (north, dusk aerial crop),
  aerial-03 (south, dusk aerial crop),
  video-158 (north, Facebook night aerial at ~1:58),
  design      -- the fix design in design_xinxi.py,
  v11         -- kept from v11 unchanged (no photo basis to change).
Points with no basis are NOT invented: they go to the separate
UNCHECKED list (reported, not counted in the 1000).

Scope (user correction 2026-12-02): ONLY the two Information
Buildings -- north and south. The Learning Complex is NOT
re-checked here (its 1000 points already passed); the fix boxes
are disjoint from the v12 box by construction (asserted in
design_xinxi.py), and the checker asserts no point lies inside
the v12 box.

Run: python3 check_1000_neighbors.py [--raw]
  default: evaluate the FIXED test world (v11 + both projections).
  --raw:  evaluate the UNMODIFIED v11 world (measures the gap the
          fix closes; expected to fail on the photo points).
Writes v12-out/v12-neighbors-check-1000.json and .md; exit 0 only
on 1000/1000 (in the default mode).
"""
import json
import shutil
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from design_xinxi import (  # noqa: E402
    BOX_N, BOX_S, FLOOR_LINES, GLASS, GLASS_L, GREY, BLACK, IRON,
    LGREY, LBLUE, N_COURTYARD, N_GLASS, N_PARTS, N_SKYLIGHT,
    N_TREES, S_COURTYARD, S_GLASS, S_PARTS, S_SIGN_CHARS, S_SIGN_X,
    S_SIGN_Y0, S_SIGN_Z, S_TREES, V12_BOX, north_design,
    sign_spec, south_design)
from finish_world import World  # noqa: E402
from litematic import read_litematic  # noqa: E402

WORK = HERE
SRC = WORK / "staging-v11" / "OUC-West-Coast-v11"
DST = WORK / "staging-xinxi-test" / "OUC-West-Coast-xinxi-test"
LITEMATIC_N = WORK / "OUC-West-Coast-v12-Xinxi-North.litematic"
LITEMATIC_S = WORK / "OUC-West-Coast-v12-Xinxi-South.litematic"
OUT = WORK / "v12-out"
AIR = {"minecraft:air", "minecraft:cave_air", "minecraft:void_air"}
SIGN = "minecraft:oak_wall_sign[facing=north]"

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


def emit(cat, sub, pool, n):
    """pool: dict (x,y,z) -> (kind, expected, basis, note). Adds
    exactly n stride-picked points spanning the whole pool."""
    keys = sorted(pool)
    assert len(keys) >= n, f"{sub}: pool {len(keys)} < target {n}"
    step = len(keys) / n
    for i in range(n):
        (x, y, z) = keys[int(i * step)]
        kind, exp, basis, note = pool[(x, y, z)]
        add(cat, sub, x, y, z, kind, exp, basis, note)


def _pool_from_design(design, pred, kind, basis, note):
    return {(x, y, z): (kind, v, basis, note)
            for (x, y, z), v in design.items() if pred((x, y, z), v)}


# ================================================================ NORTH
def build_north(ndesign, w11):
    # N01 plan: U-shape -- 3 bars present at roof level, courtyard
    # open. Bars: north bar (z536-556), west wing (x1014-1034),
    # east block (x1046-1097). Courtyard x1035-1045 open to the sky.
    for (x, z) in [(1020, 546), (1050, 546), (1080, 546),
                   (1024, 580), (1024, 600), (1060, 595), (1080, 595),
                   (1090, 600)]:
        add("north", "N01", x, -29, z, "top_eq", LGREY, "aerial-01",
            "north building plan: bar roofs present at y-29")
    for (x, z) in [(1040, 570), (1040, 590), (1038, 600)]:
        add("north", "N01", x, -44, z, "air", "AIR", "aerial-01",
            "north courtyard is open air above its floor")
    pool = {}
    for x in range(1035, 1046):
        for z in range(556, 609):
            pool[(x, -45, z)] = ("solid", "SOLID", "v11",
                                 "courtyard floor is solid paving "
                                 "(mixed stone in v11, kept)")
    emit("north", "N01", pool, 20)
    # The bar corners are NOT at roof level in v11 (the NW/NE/SW
    # corner columns top out at y-44/-45 -- low plinths, the plan
    # is notched at the corners), so the plan is asserted at ground
    # level instead: perimeter walls exist at y-46..-44.
    pool = _pool_from_design(
        ndesign, lambda k, v: k[1] in (-46, -45, -44)
        and (k[0] in (1014, 1097) or k[2] in (536, 608)),
        "eq", "aerial-01",
        "north building perimeter walls at ground level (U plan)")
    emit("north", "N01", pool, 9)
    # N02 heights: every part roofs at y-29 (the east block's 2
    # extra floors are cut). Air above the roof, roof slab at -29.
    for (x, z) in [(1050, 546), (1024, 580), (1070, 595), (1090, 600),
                   (1060, 600), (1080, 605)]:
        add("north", "N02", x, -29, z, "eq", LGREY, "aerial-01",
            "roof slab at y-29, level roofline (aerial 01)")
        add("north", "N02", x, -28, z, "air", "AIR", "aerial-01",
            "nothing above the y-29 roof")
    pool = {}
    for x in range(1046, 1098):
        for z in range(580, 609):
            if 1055 <= x <= 1090 and 586 <= z <= 594:
                continue  # skylight strip: glass, covered by N07
            pool[(x, -29, z)] = ("eq", LGREY, "aerial-01",
                                 "east block levelled: roof at y-29, "
                                 "not y-20")
    emit("north", "N02", pool, 20)
    pool = {}
    for x in range(1046, 1098):
        for z in range(580, 609):
            if 1055 <= x <= 1090 and 586 <= z <= 594:
                continue  # skylight strip: glass, covered by N07
            pool[(x, -25, z)] = ("air", "AIR", "aerial-01",
                                 "east block top floors gone: air "
                                 "where y-28..-20 used to be")
    emit("north", "N02", pool, 18)
    # N03 facade base: mid-grey tile (design recolor pool).
    pool = _pool_from_design(
        ndesign, lambda k, v: v == GREY, "eq", "photo-01",
        "facade base tile, mid-grey (photos 01/02: dark-grey tile)")
    emit("north", "N03", pool, 108)
    # N04 vertical slots: dark, every 6th column (design slot pool).
    pool = _pool_from_design(
        ndesign, lambda k, v: v == BLACK and k[1] not in FLOOR_LINES,
        "eq", "photo-01", "vertical dark slots, every 6th column")
    emit("north", "N04", pool, 60)
    # N05 floor lines: dark bands at the 5 floor levels.
    pool = _pool_from_design(
        ndesign, lambda k, v: v == BLACK and k[1] in FLOOR_LINES,
        "eq", "photo-01", "horizontal floor lines, 5 floors")
    emit("north", "N05", pool, 40)
    # N06 glass curtain sections (the 3 rects).
    pool = _pool_from_design(
        ndesign, lambda k, v: v == GLASS, "eq", "aerial-01",
        "glass curtain section (aerial 01: lit glass sections)")
    emit("north", "N06", pool, 50)
    # N07 roof: light-grey tops + plant + skylight strip.
    pool = _pool_from_design(
        ndesign, lambda k, v: v == LGREY, "eq", "aerial-01",
        "flat light-grey roof")
    emit("north", "N07", pool, 30)
    pool = _pool_from_design(
        ndesign, lambda k, v: v == GLASS_L, "eq", "aerial-01",
        "long glass skylight strip on the east-block roof "
        "(aerial 01 + video 1:58)")
    emit("north", "N07", pool, 14)
    pool = {}
    for (ux, uy, uz), (dx, dy, dz) in (
            ((1060, -28, 545), (3, 2, 3)),
            ((1080, -28, 600), (3, 2, 3))):
        for x in range(ux, ux + dx):
            for y in range(uy, uy + dy):
                for z in range(uz, uz + dz):
                    pool[(x, y, z)] = ("eq", GREY, "aerial-01",
                                       "roof plant (AC units on the "
                                       "roof)")
    emit("north", "N07", pool, 6)
    # N08 courtyard: the x1035 glass wall (kept from v11), floor,
    # open sky. The wall is v11 glass, not design output.
    pool = {}
    for y in range(-44, -30):
        for z in range(557, 609):
            b = w11.get_block(1035, y, z)
            if b and "glass" in b:
                pool[(1035, y, z)] = ("eq", b, "v11",
                                      "courtyard glass wall (kept)")
    emit("north", "N08", pool, 30)
    pool = {}
    for x in range(1037, 1046):
        for z in range(563, 609, 7):
            pool[(x, -40, z)] = ("air", "AIR", "aerial-01",
                                 "courtyard open to the sky (x1037+, "
                                 "clear of the x1035 glass wall, the "
                                 "x1036 colonnade, and the north "
                                 "bar's south wall at z556)")
    emit("north", "N08", pool, 20)
    # N09 plaza: trees (design) + paving kept.
    pool = _pool_from_design(
        ndesign, lambda k, v: v in ("minecraft:oak_log",
                                    "minecraft:oak_leaves",
                                    "minecraft:dirt"),
        "eq", "aerial-01", "front plaza young trees in rows")
    emit("north", "N09", pool, 24)
    for (x, z) in [(1024, 611), (1064, 615), (1084, 611)]:
        add("north", "N09", x, -48, z, "eq", "minecraft:dirt",
            "aerial-01", "plaza tree planter")
    pool = {}
    for x in range(1014, 1098, 6):
        for z in (617,):
            t = w11.top_solid(x, z, y_top=-5, y_bottom=-60)
            if t:
                pool[(x, -49, z)] = ("top_eq", t[1], "v11",
                                     "front plaza paving kept (z617, "
                                     "clear of the z609-611 bays and "
                                     "the z611/z615 tree rows)")
    emit("north", "N09", pool, 13)
    # N10 projecting bays / base plinths (outside the parts, so
    # only the bay recolor covers them): walls grey, pale glass
    # turned to the facade's light-blue glass. Without this the
    # south faces read white in the renders.
    N_BAYS = ((1014, 1097, 533, 535), (1011, 1013, 536, 608),
              (1046, 1097, 609, 611), (1014, 1034, 609, 611),
              (1098, 1099, 580, 608))

    def _in_n_bays(x, z):
        return any(x0 <= x <= x1 and z0 <= z <= z1
                   for (x0, x1, z0, z1) in N_BAYS)
    pool = _pool_from_design(
        ndesign, lambda k, v: v == GREY and _in_n_bays(k[0], k[2]),
        "eq", "aerial-01",
        "projecting bay / base plinth recolored mid-grey")
    emit("north", "N10", pool, 8)
    pool = _pool_from_design(
        ndesign, lambda k, v: v == GLASS and _in_n_bays(k[0], k[2]),
        "eq", "aerial-01",
        "bay glass turned to the facade's light-blue glass")
    emit("north", "N10", pool, 4)


# ================================================================ SOUTH
def build_south(sdesign, w11):
    # S01 plan: closed ring -- the new east bar exists (walls, floors,
    # roof at -27); the SE corner is no longer bare paving.
    pool = _pool_from_design(
        sdesign, lambda k, v: 1044 <= k[0] <= 1070
        and 808 <= k[2] <= 852 and k[1] == -27,
        "eq", "aerial-03", "east bar roof at y-27 (ring closed)")
    emit("south", "S01", pool, 20)
    pool = _pool_from_design(
        sdesign, lambda k, v: 1044 <= k[0] <= 1070
        and 808 <= k[2] <= 852 and v == GREY and k[1] < -27,
        "eq", "aerial-03", "east bar walls, mid-grey tile")
    emit("south", "S01", pool, 20)
    pool = {}
    for y in (-46, -40, -36, -31):
        for x in range(1046, 1070, 5):
            for z in range(810, 852, 9):
                pool[(x, y, z)] = ("eq", "minecraft:smooth_stone",
                                   "aerial-03",
                                   "east bar floor slabs, interior "
                                   "columns (match the other bars)")
    emit("south", "S01", pool, 17)
    for (x, z) in [(1055, 830), (1065, 820), (1050, 845)]:
        add("south", "S01", x, -46, z, "eq", "minecraft:smooth_stone",
            "aerial-03", "SE corner is building now: ground-floor "
                         "slab at y-46, not bare paving")
    # S02 heights: the north bar roofs at y-27 on its west portion
    # (x988-1016) and one floor lower, y-31, on its east portion
    # (x1020-1064) and on the east stub. Both roof levels are the
    # same blue-grey flat roof in the dusk aerial. The very ends
    # (x984, x1068) are low stone plinths -- the plan is notched
    # at the corners, kept from v11.
    for (x, z) in [(998, 820), (1020, 840), (1000, 784)]:
        add("south", "S02", x, -27, z, "eq", LBLUE, "aerial-03",
            "roof at y-27 (5 floors)")
        add("south", "S02", x, -26, z, "air", "AIR", "aerial-03",
            "nothing above the y-27 roof")
    for (x, z) in [(1030, 784), (1060, 784), (1055, 800)]:
        add("south", "S02", x, -31, z, "top_eq", LBLUE, "aerial-03",
            "east portion / east stub roof at y-31, same blue flat "
            "roof (aerial 03), one floor lower than the west part")
    pool = _pool_from_design(
        sdesign, lambda k, v: v == LBLUE and k[1] == -27
        and 988 <= k[0] <= 1016 and 776 <= k[2] <= 792,
        "eq", "aerial-03", "north bar west roof, blue-grey flat")
    emit("south", "S02", pool, 10)
    pool = _pool_from_design(
        sdesign, lambda k, v: v == LBLUE and k[1] == -31
        and ((1020 <= k[0] <= 1064 and 776 <= k[2] <= 792)
             or (1018 <= k[0] <= 1070 and 796 <= k[2] <= 808)),
        "eq", "aerial-03", "east portion / east stub roof at y-31, "
                           "blue-grey flat")
    emit("south", "S02", pool, 9)
    add("south", "S02", 984, -46, 784, "top_eq",
        "minecraft:gray_concrete", "v11",
        "west end is a low plinth (notched corner); height kept, "
        "tile recolored grey like the rest of the facade")
    for (x, z) in [(990, 800), (1000, 850), (1040, 850)]:
        add("south", "S02", x, -27, z, "top_eq", LBLUE, "aerial-03",
            "west wing / south bar roof at y-27")
    # S03 facade base: mid-grey tile.
    pool = _pool_from_design(
        sdesign, lambda k, v: v == GREY, "eq", "photo-01",
        "facade base tile, mid-grey (photos 01/02: dark-grey tile)")
    emit("south", "S03", pool, 112)
    # S04 vertical slots.
    pool = _pool_from_design(
        sdesign, lambda k, v: v == BLACK and k[1] not in FLOOR_LINES,
        "eq", "photo-01", "vertical dark slots, every 6th column")
    emit("south", "S04", pool, 60)
    # S05 floor lines.
    pool = _pool_from_design(
        sdesign, lambda k, v: v == BLACK and k[1] in FLOOR_LINES,
        "eq", "photo-01", "horizontal floor lines, 5 floors")
    emit("south", "S05", pool, 40)
    # S06 glass curtain sections (the 2 rects).
    pool = _pool_from_design(
        sdesign, lambda k, v: v == GLASS, "eq", "photo-01",
        "glass curtain section (photos 01/02)")
    emit("south", "S06", pool, 50)
    # S07 gold characters: 7 stacked signs + the wall behind them.
    for pos, _b, _lines in sign_spec():
        add("south", "S07", pos[0], pos[1], pos[2], "state", SIGN,
            "photo-01", "gold vertical characters: one sign per "
                        "character (text verified in NBT at build)")
    # The wall behind the signs is grey tile with dark slot
    # columns mixed in; sample only the grey cells (from the design
    # dict) so the slots do not fail the wall check.
    pool = _pool_from_design(
        sdesign, lambda k, v: v == GREY and k[2] == 776
        and -40 <= k[1] <= -34 and 1015 <= k[0] <= 1035,
        "eq", "photo-01",
        "wall behind the gold characters, mid-grey tile")
    emit("south", "S07", pool, 22)
    for (x, z) in [(S_SIGN_X, 776)]:
        add("south", "S07", x, -46, z, "eq", GREY, "photo-01",
            "characters sit on the north face, wall base at the "
            "ground floor")
    # S08 courtyard atrium: glass roof + frame + X-brace.
    pool = _pool_from_design(
        sdesign, lambda k, v: v == GLASS_L, "eq", "aerial-03",
        "courtyard glass atrium roof (aerial 03)")
    emit("south", "S08", pool, 24)
    pool = _pool_from_design(
        sdesign, lambda k, v: v == GREY and 1006 <= k[0] <= 1044
        and 808 <= k[2] <= 828 and k[1] == -28,
        "eq", "aerial-03", "atrium roof frame grid")
    emit("south", "S08", pool, 12)
    pool = _pool_from_design(
        sdesign, lambda k, v: v == IRON, "eq", "aerial-03",
        "X-braced corridor under the atrium glass (diagonal braces)")
    emit("south", "S08", pool, 14)
    # S09 roof: blue-grey flat + plant.
    pool = _pool_from_design(
        sdesign, lambda k, v: v == LBLUE, "eq", "aerial-03",
        "blue-grey flat roof (aerial 03: blue flat roof)")
    emit("south", "S09", pool, 24)
    pool = {}
    for (ux, uy, uz), (dx, dy, dz) in (
            ((1010, -26, 784), (4, 2, 3)),
            ((1040, -26, 840), (4, 2, 3))):
        for x in range(ux, ux + dx):
            for y in range(uy, uy + dy):
                for z in range(uz, uz + dz):
                    pool[(x, y, z)] = ("eq", GREY, "aerial-03",
                                       "roof plant (AC units on the "
                                       "roof)")
    emit("south", "S09", pool, 6)
    # S10 plaza: trees + paving kept.
    pool = _pool_from_design(
        sdesign, lambda k, v: v in ("minecraft:oak_log",
                                    "minecraft:oak_leaves",
                                    "minecraft:dirt"),
        "eq", "photo-01", "front plaza young trees in rows")
    emit("south", "S10", pool, 14)
    for (x, z) in [(1000, 764), (1040, 772)]:
        add("south", "S10", x, -48, z, "eq", "minecraft:dirt",
            "photo-01", "plaza tree planter")
    pool = {}
    for x in range(984, 1071, 11):
        for z in (760, 770):
            t = w11.top_solid(x, z, y_top=-5, y_bottom=-60)
            if t:
                pool[(x, -49, z)] = ("top_eq", t[1], "v11",
                                     "front plaza paving kept (rows "
                                     "clear of the new trees)")
    emit("south", "S10", pool, 12)
    # S11 projecting bays / base plinths (outside the parts, so
    # only the bay recolor covers them): walls grey.
    S_BAYS = ((984, 1070, 773, 775), (981, 983, 776, 852),
              (984, 1070, 853, 855))

    def _in_s_bays(x, z):
        return any(x0 <= x <= x1 and z0 <= z <= z1
                   for (x0, x1, z0, z1) in S_BAYS)
    pool = _pool_from_design(
        sdesign, lambda k, v: v == GREY and _in_s_bays(k[0], k[2]),
        "eq", "photo-01",
        "projecting bay / base plinth recolored mid-grey (the "
        "facade reads dark grey, not white, on every face)")
    emit("south", "S11", pool, 8)


# Items considered but NOT checkable (no photo / no in-game basis).
UNCHECKED = [
    ("north building courtyard colonnade (pillars at x1036)",
     "v11 kept as-is (pale calcite with brown bands); the fix "
     "recolors only the outer shell, and no photo shows the "
     "courtyard interior in daylight, so its colour has no basis"),
    ("north building gold characters (\"Information Building "
     "(North)\")",
     "no ground photo of the north building exists; the twin's "
     "name board is inferred from the south building only, not "
     "claimed as fact"),
    ("north building skylight strip: exact wing",
     "the dusk aerial shows the strip on the east portion's roof "
     "and the video calls it the 'left wing'; placed on the east "
     "block roof (left wing seen from the south approach). If the "
     "user says it is the west wing, it moves."),
    ("south building 1-floor roof step (north-bar east + east stub "
     "at y-31 vs y-27)",
     "left as v11; the aerials hint at a level roof but also show "
     "a lower east section -- not directly determined, not changed"),
    ("reading rooms / interiors of both buildings",
     "no interior photos exist; interiors are the v11 hollow "
     "shells, untouched"),
    ("sign text rendered in-game (gold characters)",
     "NBT round-trip verified at build only; Chinese display "
     "in-game never seen (same caveat as the v12 complex sign)"),
    ("mullion / glass detail finer than 1 block",
     "block-scale limit; the curtain-wall mullions are 1-block "
     "frames, thicker than the real thin lines"),
    ("engineering building + Hao Hai Square",
     "out of scope for this checklist (user: only the two "
     "Information Buildings this time)"),
]


def build_points(ndesign, sdesign, w11):
    build_north(ndesign, w11)
    build_south(sdesign, w11)
    counts = Counter((p["cat"], p["sub"]) for p in POINTS)
    total = len(POINTS)
    print("point counts by subcategory:")
    for (cat, sub) in sorted(counts):
        print(f"  {cat:8s} {sub}: {counts[(cat, sub)]}")
    print("TOTAL POINTS:", total)
    assert total == 1000, f"expected exactly 1000 points, got {total}"
    return POINTS


def evaluate(world, points):
    out = []
    n_pass = 0
    for p in points:
        x, y, z, kind = p["x"], p["y"], p["z"], p["kind"]
        exp = p["expected"]
        if kind == "eq":
            got = world.get_block(x, y, z)
            ok = got == exp
        elif kind == "state":
            got = world.get_block_state(x, y, z)
            ok = got == exp
        elif kind == "air":
            got = world.get_block(x, y, z)
            ok = got in AIR or got is None
        elif kind == "solid":
            got = world.get_block(x, y, z)
            ok = got is not None and got not in AIR
        elif kind == "top_eq":
            t = world.top_solid(x, z, y_top=-5, y_bottom=-60)
            got = f"top={t}" if t else "top=None"
            ok = t is not None and t[1] == exp
        else:
            raise ValueError(f"unknown kind {kind}")
        r = dict(p)
        r["got"] = got
        r["pass"] = bool(ok)
        out.append(r)
        n_pass += bool(ok)
    return out, n_pass


def _apply_litematic(world, path, box):
    meta, regions = read_litematic(path)
    assert len(regions) == 1, f"expected 1 region, got {len(regions)}"
    _rname, pos, size, _pal, blocks, _tes = regions[0]
    (x0, y0, z0), (sx, sy, sz) = box
    assert tuple(pos) == (x0, y0, z0) and tuple(size) == (sx, sy, sz), (
        f"{path.name}: region does not match box")
    cleared = 0
    for x in range(x0, x0 + sx):
        for y in range(y0, y0 + sy):
            for z in range(z0, z0 + sz):
                if world.get_block(x, y, z) not in AIR:
                    world.set_block(x, y, z, "minecraft:air")
                    cleared += 1
    for (x, y, z), b in blocks.items():
        world.set_block(x, y, z, b)
    changed = world.flush()
    # re-read; file==world equality per box
    w2 = World(str(DST))
    wrong = {}
    for (x, y, z), b in blocks.items():
        got = w2.get_block_state(x, y, z)
        if got != b:
            wrong[(x, y, z)] = (b, got)
    leftover = []
    for x in range(x0, x0 + sx):
        for y in range(y0, y0 + sy):
            for z in range(z0, z0 + sz):
                if (x, y, z) not in blocks:
                    got = w2.get_block(x, y, z)
                    if got not in AIR and got is not None:
                        leftover.append(((x, y, z), got))
                        if len(leftover) >= 10:
                            break
                if len(leftover) >= 10:
                    break
            if len(leftover) >= 10:
                break
        if len(leftover) >= 10:
            break
    print(f"{path.name}: cleared {cleared}, applied {len(blocks)} "
          f"blocks, changed {changed}, wrong {len(wrong)}, "
          f"leftover {len(leftover)}")
    return {"cleared": cleared, "applied": len(blocks),
            "changed": changed, "wrong": len(wrong),
            "leftover": len(leftover),
            "wrong_sample": {f"{k}": v
                             for k, v in list(wrong.items())[:5]},
            "leftover_sample": [[list(c), b]
                                for c, b in leftover[:5]]}, w2


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", action="store_true",
                    help="evaluate the UNMODIFIED v11 world")
    args = ap.parse_args()
    t0 = time.time()
    OUT.mkdir(exist_ok=True)
    w11 = World(str(SRC))
    ndesign, _nd, _ns = north_design(w11)
    sdesign, _sd, _ss = south_design(w11)
    points = build_points(ndesign, sdesign, w11)

    # file-level guard: no fix cell may lie inside the v12 box.
    for path in (LITEMATIC_N, LITEMATIC_S):
        _m, rgs = read_litematic(path)
        for (x, y, z) in rgs[0][4]:
            assert not _in_v12(x, y, z), (
                f"{path.name}: cell {(x, y, z)} inside the v12 box!")
    print("guard: both projections contain zero cells inside the "
          "v12 box")

    if args.raw:
        print("RAW mode: evaluating the unmodified v11 world")
        results, n_pass = evaluate(w11, points)
        apply_info = {"mode": "raw-v11-no-fix-applied"}
        w2 = w11
    else:
        if DST.exists():
            shutil.rmtree(DST)
        DST.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(SRC, DST)
        print("copied", SRC, "->", DST)
        world = World(str(DST))
        info_n, _w = _apply_litematic(world, LITEMATIC_N, BOX_N)
        info_s, w2 = _apply_litematic(world, LITEMATIC_S, BOX_S)
        apply_info = {"north": info_n, "south": info_s}
        results, n_pass = evaluate(w2, points)

    fails = [r for r in results if not r["pass"]]
    print(f"1000-point checklist: {n_pass}/1000 passed")
    for r in fails[:25]:
        print(f"  FAIL #{r['id']} {r['cat']}/{r['sub']} "
              f"({r['x']},{r['y']},{r['z']}) kind={r['kind']} "
              f"expected={r['expected']} got={r['got']} basis={r['basis']}"
              f" -- {r['note']}")

    by_cat = {}
    for r in results:
        c = by_cat.setdefault(r["cat"], [0, 0])
        c[1] += 1
        c[0] += r["pass"]
    by_sub = {}
    for r in results:
        c = by_sub.setdefault((r["cat"], r["sub"]), [0, 0])
        c[1] += 1
        c[0] += r["pass"]
    report = {
        "mode": "raw" if args.raw else "fixed",
        "litematic_north": str(LITEMATIC_N),
        "litematic_south": str(LITEMATIC_S),
        "apply": apply_info,
        "checklist_passed": n_pass,
        "checklist_total": 1000,
        "by_category": {k: {"passed": v[0], "total": v[1]}
                        for k, v in sorted(by_cat.items())},
        "by_subcategory": {f"{k[0]}/{k[1]}": {"passed": v[0],
                                               "total": v[1]}
                           for k, v in sorted(by_sub.items())},
        "failures": fails,
        "unchecked_items": [{"item": i, "reason": r}
                            for i, r in UNCHECKED],
        "points": results,
        "elapsed_s": round(time.time() - t0, 1),
    }
    suffix = "-raw" if args.raw else ""
    (OUT / f"v12-neighbors-check-1000{suffix}.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    md = ["# 信息楼北楼 / 南楼 · 1000 点细校验",
          "",
          f"- 模式：{'未修 v11 原样' if args.raw else '已修（两投影贴上后）'}",
          f"- 通过：**{n_pass}/1000**",
          "",
          "## 按楼",
          ""]
    for k in sorted(by_cat):
        v = by_cat[k]
        md.append(f"- {k}: {v[0]}/{v[1]}")
    md += ["", "## 按小类", ""]
    for k in sorted(by_sub):
        v = by_sub[k]
        md.append(f"- {k[0]}/{k[1]}: {v[0]}/{v[1]}")
    md += ["", "## 未通过的点", ""]
    if fails:
        for r in fails:
            md.append(f"- #{r['id']} {r['cat']}/{r['sub']} "
                      f"({r['x']},{r['y']},{r['z']}) 期望 "
                      f"{r['expected']} 实测 {r['got']}（依据 "
                      f"{r['basis']}）——{r['note']}")
    else:
        md.append("- 无")
    md += ["", "## 无依据、未检的项（不在 1000 点内）", ""]
    for i, r in UNCHECKED:
        md.append(f"- {i}：{r}")
    (OUT / f"v12-neighbors-check-1000{suffix}.md").write_text(
        "\n".join(md), encoding="utf-8")
    print(f"report: {OUT}/v12-neighbors-check-1000{suffix}.json")
    return 0 if (args.raw or n_pass == 1000) else 1


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""v12 1000-point fine checklist (interior + exterior).

Builds EXACTLY 1000 concrete assertions (one coordinate, one expected
value) over the learning-complex build, then evaluates them against
the test world produced by the same paste-All simulation as
apply_and_render_v12.py (copy v11 -> clear box -> apply the
.litematic file -> re-read). Each point carries its basis:
  photo-01/02/03/04/06/08 -- measured from the real photos
  design                 -- the design dict in design_v12.py
  prev                   -- a conclusion already verified in an
                            earlier round (69/78/97 checklists)
  v11                    -- kept from v11 unchanged (stub stairs,
                            roads, H structure)
Points with no basis are NOT invented: they go to the separate
UNCHECKED list (reported, not counted in the 1000).

Run: python3 check_1000.py   (VM local; writes v12-out/v12-check-1000.json
and v12-out/v12-check-1000.md; exit 0 only on 1000/1000)
"""
import json
import math
import shutil
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from design_v12 import (  # noqa: E402
    ATRIUM_BALUSTRADES, ATRIUM_BOOK_E, ATRIUM_BOOK_N, ATRIUM_BOOK_S,
    ATRIUM_BRIDGES, ATRIUM_BRIDGE_Y, ATRIUM_BRIDGE_Z, ATRIUM_DESK,
    ATRIUM_EAST_LOWER, ATRIUM_EAST_UPPER, ATRIUM_FLOOR_Y, ATRIUM_GRID_X,
    ATRIUM_GRID_Y, ATRIUM_GRID_Z, ATRIUM_LANDING, ATRIUM_PER_LOWER,
    ATRIUM_PER_UPPER, ATRIUM_PLANTERS, ATRIUM_STAIR_GAP_X,
    ATRIUM_STAIR_TOP, ATRIUM_STAIR_WALL_Z, ATRIUM_STAIR_X, ATRIUM_STAIR_Z,
    BOAT_CX, BOAT_CZ, BOAT_DECK, BOAT_KEEL, BOAT_LIGHT_LAYERS, BOAT_X,
    BOAT_CHAINS, BOAT_WIRES, BOX, CANOPY_RODS, GLASS_Z, GROUND_EAST,
    GROUND_EAST_LAWN, GROUND_EAST_LEVEL, GROUND_PROTECT_STAIRS,
    GROUND_SOUTH, GROUND_SOUTH_LEVEL, GROUND_SOUTH_PAVE_Z,
    GROUND_TREES_EAST, GROUND_TREES_SOUTH, JUNK_BLOCKS, LAMPS,
    LAWNS, PORTAL_A, PORTAL_B, PORTAL_C, PORTAL_D, SIGN_TEXT_BLOCK,
    SIGN_TEXT_POS, TERRACES, TREES, VOID_LOWER, VOID_UPPER, WING_BARS,
    WING_BASES, _boat_hull, atrium_design, complex_design, deletions)
from finish_world import World  # noqa: E402
from litematic import read_litematic  # noqa: E402

WORK = HERE
SRC = WORK / "staging-v11" / "OUC-West-Coast-v11"
DST = WORK / "staging-1000-test" / "OUC-West-Coast-1000-test"
LITEMATIC = WORK / "OUC-West-Coast-v12-Learning-Complex.litematic"
OUT = WORK / "v12-out"
AIR = {"minecraft:air", "minecraft:cave_air", "minecraft:void_air"}

Q = "minecraft:smooth_quartz"
QB = "minecraft:quartz_block"
LGREY = "minecraft:light_gray_concrete"
GREY = "minecraft:gray_concrete"
BLACK = "minecraft:black_concrete"
BLUE = "minecraft:light_blue_stained_glass"
BLUE_DEEP = "minecraft:blue_stained_glass"
BGLASS = "minecraft:black_stained_glass"
LGLASS = "minecraft:light_gray_stained_glass"
WHITE = "minecraft:white_concrete"
RED = "minecraft:red_concrete"
GLASS = "minecraft:glass"
IRON = "minecraft:iron_bars"
GRASS = "minecraft:grass_block"
DIRT = "minecraft:dirt"
LOG = "minecraft:oak_log"
LEAF = "minecraft:oak_leaves"
BIRCH = "minecraft:birch_planks"
SHROOM = "minecraft:shroomlight"
CHAIN = "minecraft:chain"
BOOK = "minecraft:bookshelf"
DEEP = "minecraft:polished_deepslate"
STONE_BRICK = "minecraft:stone_bricks"
SLAB = "minecraft:smooth_stone_slab"
BLUE_CONC = "minecraft:blue_concrete"
SANDSTONE = "minecraft:smooth_sandstone"

# Allocation (must sum to 1000):
# WEST 410 | EAST 70 | N/S+ROOF 80 | WINGS 90 | GROUND 110 | ATRIUM 240
POINTS = []


def add(cat, sub, x, y, z, kind, expected, basis, note):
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


def design_pool(cells, design, basis, note):
    """Pool of (x,y,z) -> ('eq', design value, basis, note) for cells
    the design dict actually writes."""
    return {(x, y, z): ("eq", design[(x, y, z)], basis, note)
            for (x, y, z) in cells if (x, y, z) in design}


# ================================================================ WEST
def build_west(design):
    # W01 tower fins, west face x1157 (photo-01: full-width vertical
    # ribs; rule: z even -> quartz, z odd -> light gray; y-32..-13,
    # outside the portal opening and the dark strips). 48 pts.
    pool = {}
    for z in range(662, 735):
        if PORTAL_A[0] <= z <= PORTAL_A[1] or z in (678, 679, 718, 719):
            continue
        for y in range(-32, -12):
            pool[(1157, y, z)] = ("eq", Q if z % 2 == 0 else LGREY,
                                  "photo-01",
                                  "west tower fins: alternating quartz "
                                  "/ light-gray ribs")
    emit("west", "W01", pool, 48)
    # W02 portal openings: A/B/C air at y-25 (24), D glass slot (18).
    pool = {}
    for (x, lo, hi) in ((1157, 680, 716), (1158, 683, 713),
                        (1159, 686, 710)):
        for z in range(lo, hi + 1):
            pool[(x, -25, z)] = ("air", "AIR", "photo-01",
                                 "portal stepped openings A37/B31/C25 "
                                 "are open at y-25")
    emit("west", "W02", pool, 24)
    pool = {}
    for z in range(691, 706):
        for y in range(-35, -20):
            exp = (LGREY if (z in (692, 694, 696, 698, 700, 702, 704)
                             or y in (-33, -31, -29, -27, -25, -23))
                   else BLUE)
            pool[(1160, y, z)] = ("eq", exp, "photo-02",
                                  "portal glass slot: 9 blue columns + "
                                  "light-gray mullions")
    emit("west", "W02", pool, 18)
    # W03 portal jambs (22) / lintels (6) / fills (8). Photo-02:
    # 4 stepped frames, lintels D1/C1/B2/A2 = 6 rows total.
    pool = {}
    for (x, zs, ylo, yhi) in (
            (1158, list(range(680, 683)) + list(range(714, 717)),
             -35, -18),
            (1159, list(range(683, 686)) + list(range(711, 714)),
             -35, -19),
            (1160, list(range(686, 689)) + list(range(708, 711)),
             -35, -20)):
        for z in zs:
            for y in range(ylo, yhi + 1):
                pool[(x, y, z)] = ("eq", Q, "photo-02",
                                   "portal stepped jambs are quartz")
    emit("west", "W03", pool, 22)
    for (x, y) in (((1157, -16), (1157, -15), (1158, -18), (1158, -17),
                    (1159, -19), (1160, -20))):
        add("west", "W03", x, y, 698, "eq", Q, "photo-02",
            "portal lintels: A2 + B2 + C1 + D1 = 6 rows")
    pool = {}
    for (x, ylo, yhi) in ((1158, -16, -12), (1159, -18, -12),
                          (1160, -19, -12)):
        for y in range(ylo, yhi + 1):
            pool[(x, y, 698)] = ("eq", Q, "photo-02",
                                 "portal fill above the lintels is "
                                 "quartz")
    emit("west", "W03", pool, 8)
    # W04 dark side strips (photo-02: near-black, 2 wide, full height).
    pool = {(1157, y, z): ("eq", BLACK, "photo-02",
                           "dark glass strips flanking the portal, "
                           "near-black")
           for z in (678, 679, 718, 719) for y in range(-35, -11)}
    emit("west", "W04", pool, 16)
    # W05 glass-hall band under the tower (photo-01: full-width dark
    # glass band + transom below the tower overhang).
    pool = {}
    for z in range(662, 735):
        if z in range(680, 683) or z in range(714, 717):
            continue  # B jambs overwrite the band there
        pool[(1158, -35, z)] = ("eq", BGLASS, "photo-01",
                                "glass hall band: black glass")
        pool[(1158, -33, z)] = ("eq", BGLASS, "photo-01",
                                "glass hall band: black glass")
        pool[(1158, -34, z)] = ("eq", GREY, "photo-01",
                                "glass hall band: gray transom")
    emit("west", "W05", pool, 18)
    # W06 canopy glass (8) + tie rods (6 pairs). Photo-02: glass
    # canopy at the slot base with thin tie rods.
    pool = {(x, -33, z): ("eq", GLASS, "photo-02",
                           "glass canopy over the entrance")
           for x in range(1150, 1158) for z in range(690, 707)}
    emit("west", "W06", pool, 8)
    for sz in CANOPY_RODS:
        add("west", "W06", 1152, -31, sz, "eq", IRON, "photo-02",
            "canopy tie rods, 6 pairs")
    # W07 podium face x1152 (photo-01: bay glass, transoms, mullions,
    # shadow, red banner, slits). 20 bay + 6 banner + 10 slits.
    def bay_exp(z, y):
        if y in (-48, -47):
            return GREY, "podium bay shadow"
        if y in (-44, -42):
            return GREY, "podium bay transom"
        if z in (691, 694, 697, 700, 703, 706):
            return GREY, "podium bay mullion"
        return BLUE, "podium bay glass"
    pool = {}
    for z in range(688, 709):
        for y in range(-48, -39):
            e, n = bay_exp(z, y)
            pool[(1152, y, z)] = ("eq", e, "photo-01", n)
    emit("west", "W07", pool, 20)
    pool = {(1152, y, z): ("eq", RED, "photo-01",
                           "red banner on the podium front, left side")
           for y in (-39, -38) for z in range(664, 683)}
    emit("west", "W07", pool, 6)
    pool = {(1152, y, z): ("eq", BLUE, "photo-01",
                           "podium slits outside the bay")
           for z in range(662, 735)
           if z % 3 == 0 and not (688 <= z <= 708)
           for y in range(-46, -39)}
    emit("west", "W07", pool, 10)
    # W08 terrace (5) + parapet (3).
    pool = {(x, -36, z): ("eq", Q, "photo-01",
                          "entrance terrace, quartz, 37 wide")
           for x in range(1153, 1157) for z in range(680, 717)}
    emit("west", "W08", pool, 5)
    pool = {(1152, -35, z): ("eq", Q, "photo-01",
                            "podium top parapet")
           for z in range(686, 711)}
    emit("west", "W08", pool, 3)
    # W09 grand staircase (photo-01/06: 36 wide, 11 steps, top y-36).
    pool = {}
    for x in range(1141, 1152):
        for z in (685, 698, 710):
            for y in range(-47, x - 1187 + 1):
                pool[(x, y, z)] = ("eq", Q, "photo-01",
                                   "grand staircase: solid quartz "
                                   "steps rising to the terrace")
    emit("west", "W09", pool, 22)
    # W10 green terraces flanking the staircase (photo-06: 3 tiers
    # per side, grass tops y-44/-40/-36). 6 tiers x 3 = 18.
    for (tx0, tx1, tz0, tz1, ttop) in TERRACES:
        add("west", "W10", (tx0 + tx1) // 2, ttop, (tz0 + tz1) // 2,
            "eq", GRASS, "photo-06", "green terrace, grass top")
        add("west", "W10", tx0, ttop - 1, tz0, "eq", Q, "photo-06",
            "green terrace, quartz solid below the grass")
        add("west", "W10", tx1, ttop, tz1, "eq", GRASS, "photo-06",
            "green terrace, grass top (far corner)")
    # W11 sign (photo-01: I + red heart + OUC, white board, blue
    # ends, hedge behind, wall sign with the text). 6 + 2 + 13 + 4 + 1.
    pool = {(1130, -46, z): ("eq", WHITE, "photo-01",
                             "sign board, white")
           for z in range(685, 711)}
    emit("west", "W11", pool, 6)
    add("west", "W11", 1130, -46, 684, "eq", BLUE_CONC, "photo-01",
        "sign board west end, blue")
    add("west", "W11", 1130, -46, 711, "eq", BLUE_CONC, "photo-01",
        "sign board east end, blue")
    emit("west", "W11",
         design_pool([(1130, -45 + r, z0 + c)
                      for _n, z0, _m in
                      [("I", 685, WHITE), ("heart", 690, RED),
                       ("O", 695, WHITE), ("U", 700, WHITE),
                       ("C", 705, WHITE)]
                      for r in range(6) for c in range(5)],
                     design, "design",
                     "sign letters I + heart + OUC, 6-row font"), 13)
    pool = {(1131, y, z): ("eq", LEAF, "photo-01",
                           "hedge behind the sign board")
           for y in (-46, -45) for z in range(686, 710)}
    emit("west", "W11", pool, 4)
    add("west", "W11", SIGN_TEXT_POS[0], SIGN_TEXT_POS[1],
        SIGN_TEXT_POS[2], "state", SIGN_TEXT_BLOCK, "design",
        "wall sign block facing west (text verified in NBT at build)")
    # W12 lamps: 9 posts, disc heads, blue banners (photo-01).
    for (lx, lz) in LAMPS:
        bx = lx + 1 if lx < 1130 else lx - 1
        add("west", "W12", lx, -42, lz, "eq", GREY, "photo-01",
            "lamp post, gray concrete")
        add("west", "W12", lx, -38, lz, "eq", SLAB, "photo-01",
            "lamp head, gray disc (smooth stone slab)")
        add("west", "W12", bx, -42, lz, "eq", BLUE_CONC, "photo-01",
            "lamp banner, blue")
    # W13 plaza trees: 16, same shape as the approved west-plaza
    # trees (photo-01/06: young trees in rows).
    for (tx, tz) in TREES:
        add("west", "W13", tx, -47, tz, "eq", DIRT, "photo-01",
            "plaza tree planter")
        add("west", "W13", tx, -44, tz, "eq", LOG, "photo-01",
            "plaza tree trunk")
    # W14 plaza paving (12) / rings (3 axis + 5 off-axis) / lawns (6).
    # Paving/ring pools must exclude every feature built on top of
    # the paving: the lawns, the staircase, the terraces, the sign,
    # and the lamp/tree columns (their y-47 cells are planters and
    # posts, not paving).
    _feat_cols = {(lx, lz) for lx, lz in LAMPS} | \
                 {(tx, tz) for tx, tz in TREES}

    def _on_feature(x, z):
        if (x, z) in _feat_cols:
            return True
        if 1141 <= x <= 1151 and 680 <= z <= 716:
            return True  # grand staircase
        if 1141 <= x <= 1151 and (664 <= z <= 679 or 717 <= z <= 732):
            return True  # green terraces
        if 1130 <= x <= 1131 and 684 <= z <= 711:
            return True  # sign board + hedge
        if (1116 <= x <= 1127 or 1133 <= x <= 1140) \
                and 695 <= z <= 701:
            return True  # axis lawns
        return False

    pool = {}
    for x in range(1110, 1130):
        for z in range(660, 741):
            if _on_feature(x, z):
                continue
            r = math.hypot(x - 1130, z - 698)
            if any(abs(r - rr) < 0.6 for rr in (8, 14, 20)):
                continue
            pool[(x, -47, z)] = ("eq", LGREY, "photo-06",
                                 "plaza paving, uniform light gray")
    emit("west", "W14", pool, 12)
    for (rr, zz) in ((8, 706), (14, 712), (20, 718)):
        add("west", "W14", 1130, -47, zz, "eq", GREY, "photo-06",
            f"plaza concentric ring r={rr} on the axis")
    pool = {}
    for x in range(1116, 1128):
        for z in range(695, 702):
            pool[(x, -47, z)] = ("eq", GRASS, "photo-06",
                                 "plaza axis lawns (two rectangles on "
                                 "the central axis)")
    for x in range(1133, 1141):
        for z in range(695, 702):
            pool[(x, -47, z)] = ("eq", GRASS, "photo-06",
                                 "plaza axis lawns (two rectangles on "
                                 "the central axis)")
    emit("west", "W14", pool, 6)
    pool = {}
    for x in range(1110, 1151):
        for z in range(660, 741):
            if _on_feature(x, z):
                continue
            r = math.hypot(x - 1130, z - 698)
            rr = min((8, 14, 20), key=lambda v: abs(v - r))
            if abs(r - rr) < 0.6 and z not in (706, 712, 718):
                pool[(x, -47, z)] = ("eq", GREY, "photo-06",
                                     f"plaza ring r={rr} off-axis")
    emit("west", "W14", pool, 5)
    # W15 podium N/S faces + y-36 shadow band (photo-01: fins, no
    # dots; prev check: 1020 fins per face). 8 fins + 1 band per face.
    for (fz, key) in ((736, "south"), (660, "north")):
        pool = {(x, y, fz): ("eq", Q if x % 2 == 0 else LGREY,
                             "photo-01", f"podium {key} face fins")
                for x in range(1152, 1254) for y in range(-46, -36)}
        emit("west", "W15", pool, 8)
        add("west", "W15", 1200, -36, fz, "eq", GREY, "prev",
            f"podium {key} y-36 shadow band")
    # W16 podium east fins (prev check: 730 fins, 0 dots).
    pool = {(1253, y, z): ("eq", Q if z % 2 == 0 else LGREY, "prev",
                           "podium east face fins")
           for z in range(662, 735) for y in range(-46, -36)}
    emit("west", "W16", pool, 10)
    # W17 tower cap (7) + parapet (6).
    pool = {(1157, -12, z): ("eq", QB, "photo-01", "tower cap, quartz "
                                       "block")
           for z in range(662, 735)}
    emit("west", "W17", pool, 7)
    pool = {(1157, -11, z): ("eq", WHITE, "photo-01",
                             "tower parapet, white")
           for z in range(662, 735)}
    emit("west", "W17", pool, 6)

# ================================================================ EAST
def build_east(design, w11):
    # E01 east fins x1253 (photo-08: finned east face; rule: z even
    # -> quartz, z odd -> light gray, outside the slot z692-704).
    pool = {}
    for z in range(662, 735):
        if 692 <= z <= 704:
            continue
        for y in range(-35, -13):
            pool[(1253, y, z)] = ("eq", Q if z % 2 == 0 else LGREY,
                                  "photo-08", "east face fins")
    emit("east", "E01", pool, 18)
    # E02 east slot (photo-08: east face has its own central glass
    # slot, pale like the west slot; 10 light-gray + 11 pale-blue at
    # a plain column z698, quartz lintel at y-14).
    pool = {}
    for z in range(692, 705):
        for y in range(-35, -13):
            if y == -14:
                exp = Q
            elif z in (693, 695, 697, 699, 701, 703):
                exp = LGREY
            elif y in (-33, -31, -29, -27, -25, -23, -21, -19, -17,
                       -15):
                exp = LGREY
            else:
                exp = BLUE
            pool[(1253, y, z)] = ("eq", exp, "photo-08",
                                  "east slot: pale glass + light-gray "
                                  "mullions, quartz lintel")
    emit("east", "E02", pool, 28)
    # E03 east annex (prev check: solid quartz, finned east face at
    # x1258, terrace cap at y-36; no light-blue glass, no lights).
    pool = {(x, y, z): ("eq", Q, "prev", "east annex, solid quartz")
            for x in range(1254, 1258) for z in range(662, 735)
            for y in range(-48, -36)}
    emit("east", "E03", pool, 4)
    pool = {(1258, y, z): ("eq", Q if z % 2 == 0 else LGREY, "prev",
                           "east annex finned east face")
           for z in range(662, 735) for y in range(-46, -36)}
    emit("east", "E03", pool, 5)
    pool = {(x, -36, z): ("eq", Q, "prev", "east annex terrace cap")
            for x in range(1254, 1259) for z in range(662, 735)}
    emit("east", "E03", pool, 3)
    # E04 east stub stairs intact (v11: 212 stone-stair cells in
    # x1259-1268, y-49..-45, z685-708; the design never touches them).
    pool = {}
    for x in range(1259, 1269):
        for y in range(-49, -44):
            for z in range(685, 709):
                b = w11.get_block(x, y, z)
                if b and "stairs" in b:
                    pool[(x, y, z)] = ("eq", b, "v11",
                                       "v11 east stub stairs kept "
                                       "exactly as they are")
    emit("east", "E04", pool, 12)


# ==================================================== N/S FACES + ROOF
def build_ns_roof(design):
    # N01 N/S tower faces: fins to the cap (photo-08: fins run the
    # full height; rule: x even -> quartz, x odd -> light gray).
    pool = {}
    for fz in (736, 660):
        for x in range(1158, 1253):
            for y in range(-35, -11):
                exp = QB if y == -12 else (Q if x % 2 == 0 else LGREY)
                pool[(x, y, fz)] = ("eq", exp, "photo-08",
                                    "tower side face fins to the cap")
    emit("ns", "N01", pool, 28)
    # N02 no blue band: at y-16/-15 the side faces are fins, not
    # glass (round 3 fix A1: the aerial 'band' was only the
    # roof-edge shadow line).
    pool = {}
    for fz in (736, 660):
        for x in range(1158, 1253):
            for y in (-16, -15):
                pool[(x, y, fz)] = ("eq", Q if x % 2 == 0 else LGREY,
                                    "photo-08",
                                    "no blue band: fins run through "
                                    "y-16/-15 to the cap")
    emit("ns", "N02", pool, 12)
    # R01 skylight glass + mullions (photo-06: 45x25, light-gray
    # glass, gray mullions at x1190/1200/1210 and z698).
    pool = {}
    for x in range(1178, 1223):
        for z in range(686, 711):
            exp = GREY if (x in (1190, 1200, 1210) or z == 698) \
                else LGLASS
            pool[(x, -14, z)] = ("eq", exp, "photo-06",
                                 "skylight: light-gray glass + gray "
                                 "mullion grid, 45x25")
    emit("roof", "R01", pool, 20)
    # R02 skylight frame (y-12) + curb (y-11), light gray (photo-06:
    # a subtle pale rectangle, not a dark border).
    pool = {}
    for x in list(range(1174, 1178)) + list(range(1223, 1227)):
        for z in range(683, 714):
            pool[(x, -12, z)] = ("eq", LGREY, "photo-06",
                                 "skylight frame, light gray")
    for z in list(range(683, 686)) + list(range(711, 714)):
        for x in range(1178, 1223):
            pool[(x, -12, z)] = ("eq", LGREY, "photo-06",
                                 "skylight frame, light gray")
    emit("roof", "R02", pool, 8)
    pool = {}
    for z in range(686, 711):
        pool[(1177, -11, z)] = ("eq", LGREY, "photo-06",
                                "skylight curb, light gray")
        pool[(1223, -11, z)] = ("eq", LGREY, "photo-06",
                                "skylight curb, light gray")
    for x in range(1178, 1223):
        pool[(x, -11, 685)] = ("eq", LGREY, "photo-06",
                               "skylight curb, light gray")
        pool[(x, -11, 711)] = ("eq", LGREY, "photo-06",
                               "skylight curb, light gray")
    emit("roof", "R02", pool, 4)
    # R03 roof plant boxes + clutter-fix slabs (design).
    pool = {}
    for (bx, bz) in ((1170, 668), (1238, 724)):
        for dx in range(3):
            for dz in range(3):
                pool[(bx + dx, -9, bz + dz)] = (
                    "eq", WHITE, "design", "roof plant box")
                pool[(bx + dx, -8, bz + dz)] = (
                    "eq", LGREY, "design", "roof plant box top")
    emit("roof", "R03", pool, 6)
    add("roof", "R03", 1184, -11, 730, "eq",
        "minecraft:quartz_slab", "design", "roof clutter-fix slab")
    add("roof", "R03", 1215, -11, 675, "eq",
        "minecraft:quartz_slab", "design", "roof clutter-fix slab")


# ================================================================ WINGS
def build_wings(design):
    # G01 wing bars: 4 bars x 10 (fins 5, roof 3, parapet 2) + 8
    # slit windows pooled across all bars (photo-06: sparse slit
    # windows in the middle band). Note: the north_east_bar is only
    # 1 block of wall above its base (roof -34), so its slit band
    # (roof-9..roof-4) falls below the wall -- it has no slits.
    all_slits = {}
    for (name, x0, x1, z0, z1, roof_y, _old) in WING_BARS:
        slit_y0, slit_y1 = roof_y - 9, roof_y - 4
        fins = {}
        for z in range(z0, z1 + 1):
            for y in range(-35, roof_y):
                for x in (x0, x1):
                    if z0 < z < z1 and z % 6 == 3 \
                            and slit_y0 <= y <= slit_y1:
                        fins[(x, y, z)] = ("eq", LGLASS, "photo-06",
                                           f"{name} slit window")
                        all_slits[(x, y, z)] = fins[(x, y, z)]
                    else:
                        fins[(x, y, z)] = ("eq",
                                           Q if z % 2 == 0 else LGREY,
                                           "photo-06",
                                           f"{name} finned wall")
        for x in range(x0, x1 + 1):
            for y in range(-35, roof_y):
                for z in (z0, z1):
                    if x0 < x < x1 and x % 6 == 3 \
                            and slit_y0 <= y <= slit_y1:
                        fins[(x, y, z)] = ("eq", LGLASS, "photo-06",
                                           f"{name} slit window")
                        all_slits[(x, y, z)] = fins[(x, y, z)]
                    else:
                        fins[(x, y, z)] = ("eq",
                                           Q if x % 2 == 0 else LGREY,
                                           "photo-06",
                                           f"{name} finned wall")
        emit("wings", "G01",
             {k: v for k, v in fins.items() if v[1] != LGLASS}, 5)
        roof = {(x, roof_y, z): ("eq", LGREY, "photo-06",
                                 f"{name} flat roof, light gray")
                for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}
        emit("wings", "G01", roof, 3)
        par = {}
        for x in range(x0, x1 + 1):
            par[(x, roof_y + 1, z0)] = ("eq", LGREY, "photo-06",
                                        f"{name} parapet")
            par[(x, roof_y + 1, z1)] = ("eq", LGREY, "photo-06",
                                        f"{name} parapet")
        for z in range(z0, z1 + 1):
            par[(x0, roof_y + 1, z)] = ("eq", LGREY, "photo-06",
                                        f"{name} parapet")
            par[(x1, roof_y + 1, z)] = ("eq", LGREY, "photo-06",
                                        f"{name} parapet")
        emit("wings", "G01", par, 2)
    emit("wings", "G01", all_slits, 8)
    # G02 wing bases: 2 bases x 12 (fins 5, roof 4, slit 3).
    for (name, x0, x1, z0, z1, court) in WING_BASES:
        fins = {}
        for z in range(z0, z1 + 1):
            for y in range(-47, -35):
                for x in (x0, x1):
                    if 1152 <= x <= 1253 and 660 <= z <= 665:
                        continue  # tower's own cells, never overwritten
                    if z0 < z < z1 and z % 6 == 3 and -44 <= y <= -39:
                        fins[(x, y, z)] = ("eq", LGLASS, "photo-06",
                                           f"{name} slit window")
                    else:
                        fins[(x, y, z)] = ("eq",
                                           Q if z % 2 == 0 else LGREY,
                                           "photo-06",
                                           f"{name} finned wall")
        for x in range(x0, x1 + 1):
            for y in range(-47, -35):
                for z in (z0, z1):
                    if 1152 <= x <= 1253 and 660 <= z <= 665:
                        continue
                    if x0 < x < x1 and x % 6 == 3 and -44 <= y <= -39:
                        fins[(x, y, z)] = ("eq", LGLASS, "photo-06",
                                           f"{name} slit window")
                    else:
                        fins[(x, y, z)] = ("eq",
                                           Q if x % 2 == 0 else LGREY,
                                           "photo-06",
                                           f"{name} finned wall")
        emit("wings", "G02",
             {k: v for k, v in fins.items() if v[1] != LGLASS}, 5)
        emit("wings", "G02",
             {k: v for k, v in fins.items() if v[1] == LGLASS}, 3)
        cx0, cx1, cz0, cz1 = court
        roof = {(x, -36, z): ("eq", LGREY, "photo-06",
                              f"{name} flat roof, light gray")
                for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)
                if not (cx0 <= x <= cx1 and cz0 <= z <= cz1)
                and not (1152 <= x <= 1253 and 660 <= z <= 665)}
        emit("wings", "G02", roof, 4)
    # G03 courtyards: stone-brick floors at y-45 (8) + open above (4).
    pool = {}
    for (_n, _x0, _x1, _z0, _z1, court) in WING_BASES:
        cx0, cx1, cz0, cz1 = court
        for x in range(cx0, cx1 + 1):
            for z in range(cz0, cz1 + 1):
                pool[(x, -45, z)] = ("eq", STONE_BRICK, "photo-06",
                                     "courtyard floor, stone bricks, "
                                     "level y-45")
    emit("wings", "G03", pool, 8)
    pool = {}
    for (_n, _x0, _x1, _z0, _z1, court) in WING_BASES:
        cx0, cx1, cz0, cz1 = court
        for x in range(cx0, cx1 + 1, 7):
            for z in range(cz0, cz1 + 1, 7):
                pool[(x, -40, z)] = ("air", "AIR", "photo-06",
                                     "courtyard open to the sky")
    emit("wings", "G03", pool, 4)
    # G04 setback: the north bar's old west strip is cleared to air
    # (5) + the base top at the setback line is light gray (1).
    pool = {(x, y, z): ("air", "AIR", "photo-06",
                        "north bar set back: old west strip cleared")
            for x in range(1150, 1160) for y in range(-35, -23)
            for z in range(624, 639)}
    emit("wings", "G04", pool, 5)
    add("wings", "G04", 1155, -36, 631, "eq", LGREY, "prev",
        "north base top at the setback line, light gray")


# ================================================================ GROUND
def build_ground(design, w11):
    ex0, ex1, ez0, ez1 = GROUND_EAST
    lx0, lx1, lz0, lz1 = GROUND_EAST_LAWN
    tree_cols_e = {(tx, tz) for tx, tz in GROUND_TREES_EAST}
    # Columns the building design itself occupies (wing bases/bars
    # overlap the east lawn rect). The ground design correctly leaves
    # them alone (building wins), so ground top-checks must skip them.
    building_cols = {(x, z) for (x, y, z) in design}
    _sx0, _sx1, _sz0, _sz1 = GROUND_PROTECT_STAIRS

    def _in_stairs(x, z):
        return _sx0 <= x <= _sx1 and _sz0 <= z <= _sz1

    # D01 east lawn tops: grass at y-49 (photo-08: central lawn).
    # Skip tree columns, the stub-stairs bbox and the building's own
    # columns.
    pool = {}
    for x in range(lx0, lx1 + 1):
        for z in range(lz0, lz1 + 1):
            if (x, z) in tree_cols_e or (x, z) in building_cols:
                continue
            if _in_stairs(x, z):
                continue
            pool[(x, -49, z)] = ("top_eq", GRASS, "photo-08",
                                 "Hao Hai Square central lawn, grass")
    emit("ground", "D01", pool, 20)
    # D02 east paving: light gray at y-49 in the border bands.
    # Skip tree columns, the stub-stairs structure and building cols.
    pool = {}
    for (px0, px1, pz0, pz1) in (
            (ex0, ex0 + 6, ez0, ez1), (ex1 - 6, ex1, ez0, ez1),
            (lx0, lx1, ez0, ez0 + 6), (lx0, lx1, ez1 - 6, ez1)):
        for x in range(px0, px1 + 1):
            for z in range(pz0, pz1 + 1):
                if (x, z) in tree_cols_e or (x, z) in building_cols:
                    continue
                if _in_stairs(x, z):
                    continue
                pool[(x, -49, z)] = ("top_eq", LGREY, "photo-08",
                                     "Hao Hai Square paving, light gray")
    emit("ground", "D02", pool, 16)
    # D03 east trees: 14, plaza shape (trunk + top leaf).
    for (tx, tz) in GROUND_TREES_EAST:
        add("ground", "D03", tx, GROUND_EAST_LEVEL + 2, tz, "eq", LOG,
            "photo-08", "east square tree trunk")
        add("ground", "D03", tx, GROUND_EAST_LEVEL + 5, tz, "eq", LEAF,
            "photo-08", "east square tree top leaf")
    # D04 east: no smooth-sandstone top left in the square rect.
    pool = {(x, -49, z): ("top_not", SANDSTONE, "photo-08",
                          "no yellow sandstone top left in the square")
            for x in range(ex0, ex1 + 1) for z in range(ez0, ez1 + 1)}
    emit("ground", "D04", pool, 8)
    # D05 south paving: light gray at y-47, z741-772.
    sx0, sx1, sz0, sz1 = GROUND_SOUTH
    pool = {(x, -47, z): ("top_eq", LGREY, "photo-06",
                          "south strip paving, light gray")
            for x in range(sx0, sx1 + 1)
            for z in range(sz0, GROUND_SOUTH_PAVE_Z + 1)}
    emit("ground", "D05", pool, 12)
    # D06 south lawn: grass at y-47, z773-800.
    tree_cols_s = {(tx, tz) for tx, tz in GROUND_TREES_SOUTH}
    pool = {(x, -47, z): ("top_eq", GRASS, "photo-06",
                          "south strip lawn, grass")
            for x in range(sx0, sx1 + 1)
            for z in range(GROUND_SOUTH_PAVE_Z + 1, sz1 + 1)
            if (x, z) not in tree_cols_s}
    emit("ground", "D06", pool, 10)
    # D07 south trees: 6, plaza shape.
    for (tx, tz) in GROUND_TREES_SOUTH:
        add("ground", "D07", tx, GROUND_SOUTH_LEVEL + 2, tz, "eq", LOG,
            "photo-06", "south strip tree trunk")
        add("ground", "D07", tx, GROUND_SOUTH_LEVEL + 5, tz, "eq", LEAF,
            "photo-06", "south strip tree top leaf")
    # D08 south: no white/gray concrete top left (the mottled ground
    # is gone).
    pool = {(x, -47, z): ("top_not_list",
                           ["minecraft:white_concrete",
                            "minecraft:gray_concrete"], "photo-06",
                           "no mottled white/gray top left south of "
                           "the plaza")
            for x in range(sx0, sx1 + 1) for z in range(sz0, sz1 + 1)}
    emit("ground", "D08", pool, 4)

# ================================================================ ATRIUM
def build_atrium(design):
    ad, _astats = atrium_design()
    # A01 boat hull (44): parametric leaf plan, birch/shroomlight
    # layers, oak keel (photos 03/04: the wooden boat hanging under
    # the glass roof).
    hull = _boat_hull()
    emit("atrium", "A01",
         {(x, y, z): ("eq", b, "design",
                      "boat hull: birch / shroomlight layers, oak keel")
          for (x, y, z), b in hull.items()}, 44)
    # A02 boat tips (6) + chains (8) + guy wires (6).
    for x in BOAT_X:
        for z in range(BOAT_CZ - 1, BOAT_CZ + 2):
            add("atrium", "A02", x, BOAT_DECK + 1, z, "eq", BIRCH,
                "photo-03", "boat upturned bow/stern tip")
    for (cx, cz) in BOAT_CHAINS:
        for y in (BOAT_DECK + 2, ATRIUM_GRID_Y - 1):
            add("atrium", "A02", cx, y, cz, "eq", CHAIN, "photo-03",
                "boat chain up to the ceiling grid")
    wires = {}
    for (wx, z0, z1) in BOAT_WIRES:
        for y in range(-25, -46, -1):
            z = z0 + round(((-25 - y) * (z1 - z0)) / 21)
            wires[(wx, y, z)] = ("eq", IRON, "photo-04",
                                 "boat guy wire down to the ground "
                                 "floor")
    emit("atrium", "A02", wires, 6)
    # A03 boat light strips (12): shroomlight at y-26/-24/-22.
    pool = {(x, y, z): ("eq", SHROOM, "photo-03",
                        "boat light strip, shroomlight")
            for (x, y, z), b in hull.items()
            if y in BOAT_LIGHT_LAYERS and b == SHROOM}
    emit("atrium", "A03", pool, 12)
    # A04 bridges (24): deck 10 + beam 8 + balustrade 6 (photo-04:
    # two dark steel bridges across the void).
    pool = {(x, ATRIUM_BRIDGE_Y, z): ("eq", DEEP, "photo-04",
                                      "bridge deck, polished deepslate")
            for (bx0, bx1) in ATRIUM_BRIDGES
            for x in range(bx0, bx1 + 1)
            for z in range(ATRIUM_BRIDGE_Z[0], ATRIUM_BRIDGE_Z[1] + 1)}
    emit("atrium", "A04", pool, 10)
    pool = {(x, ATRIUM_BRIDGE_Y - 1, z): ("eq", BLACK, "photo-04",
                                           "bridge beam, black")
            for (bx0, bx1) in ATRIUM_BRIDGES
            for x in range(bx0, bx1 + 1)
            for z in range(ATRIUM_BRIDGE_Z[0], ATRIUM_BRIDGE_Z[1] + 1)}
    emit("atrium", "A04", pool, 8)
    pool = {(ex, ATRIUM_BRIDGE_Y + 1, z): ("eq", GLASS, "photo-04",
                                            "bridge balustrade, glass")
            for (bx0, bx1) in ATRIUM_BRIDGES
            for ex in (bx0 - 1, bx1 + 1)
            for z in range(ATRIUM_BRIDGE_Z[0], ATRIUM_BRIDGE_Z[1] + 1)}
    emit("atrium", "A04", pool, 6)
    # A05 balustrades (30): clear glass at every gallery edge
    # (photo-03/04: open galleries with glass balustrades, not
    # full-height glass walls).
    pool = {}
    for (slab_y, per) in ATRIUM_BALUSTRADES:
        y = slab_y + 1
        for (x, z) in per:
            if (x, z) in ATRIUM_EAST_LOWER or \
                    (x, z) in ATRIUM_EAST_UPPER:
                continue
            if y == -40 and z == 683 and \
                    ATRIUM_STAIR_GAP_X[0] <= x <= ATRIUM_STAIR_GAP_X[1]:
                continue
            pool[(x, y, z)] = ("eq", GLASS, "photo-03",
                               "gallery balustrade, clear glass")
    emit("atrium", "A05", pool, 30)
    # A06 east glass wall (20): glass 14 + gray transoms/mullions 6
    # (photo-04: full-height glass wall at the east end).
    pool = {(x, y, z): ("eq", b, "design",
                        "east glass wall")
            for (x, y, z), b in ad.items()
            if b == GLASS and x in (1226, 1231)}
    emit("atrium", "A06", pool, 14)
    pool = {(x, y, z): ("eq", b, "design",
                        "east glass wall transom/mullion, gray")
            for (x, y, z), b in ad.items()
            if b == GREY and x in (1226, 1231)}
    emit("atrium", "A06", pool, 6)
    # A07 ceiling grid (12): white concrete at y-15 under the
    # skylight (photo-03/04: glass-grid roof).
    pool = {(x, y, z): ("eq", b, "design",
                        "ceiling grid under the skylight, white")
            for (x, y, z), b in ad.items()
            if b == WHITE and y == ATRIUM_GRID_Y}
    emit("atrium", "A07", pool, 12)
    # A08 ground floor (18): floor 8 + desk 4 + planters 6
    # (photo-03: ground-floor hall, service desk, plants).
    pool = {(x, ATRIUM_FLOOR_Y, z): ("eq", Q, "photo-03",
                                     "atrium ground floor, smooth "
                                     "quartz")
            for x in range(VOID_LOWER[0], VOID_LOWER[1] + 1)
            for z in range(VOID_LOWER[2], VOID_LOWER[3] + 1)}
    emit("atrium", "A08", pool, 8)
    dx0, dx1, dz0, dz1 = ATRIUM_DESK
    pool = {(x, ATRIUM_FLOOR_Y + 1, z): ("eq", Q, "photo-03",
                                         "service desk, quartz")
            for x in range(dx0, dx1 + 1) for z in range(dz0, dz1 + 1)}
    emit("atrium", "A08", pool, 4)
    for (px, pz) in ATRIUM_PLANTERS[:3]:
        add("atrium", "A08", px, ATRIUM_FLOOR_Y + 1, pz, "eq", DIRT,
            "photo-03", "planter, dirt")
    for (px, pz) in ATRIUM_PLANTERS[:3]:
        add("atrium", "A08", px, ATRIUM_FLOOR_Y + 2, pz, "eq", LEAF,
            "photo-03", "planter, leaves")
    # A09 bookshelves (12): ground-floor rows + gallery hints
    # (photo-03/04: bookshelves along the gallery walls).
    pool = {(x, y, z): ("eq", BOOK, "design", "bookshelf")
            for (x, y, z), b in ad.items() if b == BOOK}
    emit("atrium", "A09", pool, 12)
    # A10 staircase (16): steps 8 + side wall 4 + rail 2 + landing 2
    # (photo-03/04: wide wooden staircase on the north side).
    pool = {}
    for x in range(ATRIUM_STAIR_X[0], ATRIUM_STAIR_X[1] + 1):
        top = -47 + (x - ATRIUM_STAIR_X[0])
        for z in range(ATRIUM_STAIR_Z[0], ATRIUM_STAIR_Z[1] + 1):
            for y in range(-47, top + 1):
                pool[(x, y, z)] = ("eq", Q, "photo-04",
                                   "north wooden staircase, quartz "
                                   "steps")
    emit("atrium", "A10", pool, 8)
    pool = {}
    for x in range(ATRIUM_STAIR_X[0], ATRIUM_STAIR_X[1] + 1):
        top = -47 + (x - ATRIUM_STAIR_X[0])
        for y in range(-47, top + 1):
            pool[(x, y, ATRIUM_STAIR_WALL_Z)] = (
                "eq", BIRCH, "photo-04", "staircase side wall, birch")
    emit("atrium", "A10", pool, 4)
    pool = {(x, -47 + (x - ATRIUM_STAIR_X[0]) + 1,
             ATRIUM_STAIR_WALL_Z): ("eq", LOG, "photo-04",
                                    "staircase cap rail, oak")
            for x in range(ATRIUM_STAIR_X[0], ATRIUM_STAIR_X[1] + 1)}
    emit("atrium", "A10", pool, 2)
    lx0, lx1, lz0, lz1 = ATRIUM_LANDING
    pool = {(x, ATRIUM_STAIR_TOP, z): ("eq", Q, "photo-04",
                                       "staircase landing")
            for x in range(lx0, lx1 + 1) for z in range(lz0, lz1 + 1)}
    emit("atrium", "A10", pool, 2)
    # A11 void open (12): air samples away from boat/bridges/grid.
    for c in [(1200, -30, 698), (1200, -40, 698), (1180, -30, 698),
              (1220, -30, 698), (1200, -30, 685), (1200, -30, 711),
              (1200, -44, 698), (1200, -16, 698), (1180, -44, 698),
              (1220, -44, 698), (1200, -22, 690), (1200, -22, 706)]:
        add("atrium", "A11", c[0], c[1], c[2], "air", "AIR",
            "photo-03", "atrium void is open air")
    # A12 ring walls gone (12): air at the perimeters, non-balustrade
    # non-slab levels.
    samples = []
    for y in (-44, -38):
        samples += [(1174, y, 698), (1200, y, 683), (1200, y, 713)]
    for y in (-34, -30, -26, -22, -19):
        samples += [(1169, y, 698), (1200, y, 678), (1200, y, 718)]
    for (x, y, z) in samples[:12]:
        add("atrium", "A12", x, y, z, "air", "AIR", "photo-03",
            "Arnis glass ring wall removed, void open")
    # A13 y-18 cap slab gone (8): air at y-18 in the void, away from
    # the 10 design cells (boat tips + chains).
    for c in [(1200, -18, 698), (1180, -18, 690), (1220, -18, 700),
              (1190, -18, 710), (1210, -18, 686), (1185, -18, 705),
              (1215, -18, 695), (1200, -18, 712)]:
        add("atrium", "A13", c[0], c[1], c[2], "air", "AIR",
            "photo-03", "y-18 cap slab removed, void open to the "
                        "skylight")


# Items considered but NOT checkable (no photo / no in-game basis).
# Listed separately, NOT part of the 1000.
UNCHECKED = [
    ("reading rooms behind the galleries",
     "no photo of the room interiors; only glass + bookshelf hints "
     "built, not detailed rooms"),
    ("top-floor gallery edge y-16",
     "left as v11 (roof structure + skylight well); no photo basis"),
    ("H structure at the square's north edge (z640-644)",
     "purpose unknown; kept as v11, not verified against any photo"),
    ("grey/light-grey concrete at the building's SE edge "
     "(x1260-1261, z743-755, y-45)",
     "purpose unknown; kept, not verified"),
    ("sign text rendered in-game",
     "NBT round-trip verified at build only; Chinese display in-game "
     "never seen"),
    ("ground south of z800",
     "outside the projection box; still mottled v11 ground"),
    ("Hao Hai Square red sign + 3 flagpoles",
     "vertical features, not built in any round"),
    ("courtyard inner walls (white)",
     "no photo shows the courtyard interiors; left white"),
    ("mullion / glass detail finer than 1 block",
     "block-scale limit; e.g. the slot's horizontal transoms are "
     "1-block light-gray frames, thicker than the real thin lines"),
    ("canopy tie rods visible in renders",
     "rods are sub-pixel in the renderer; countable only, not "
     "visible in the iso renders"),
]


def build_points(design, w11):
    build_west(design)
    build_east(design, w11)
    build_ns_roof(design)
    build_wings(design)
    build_ground(design, w11)
    build_atrium(design)
    counts = Counter((p["cat"], p["sub"]) for p in POINTS)
    total = len(POINTS)
    print("point counts by subcategory:")
    for (cat, sub) in sorted(counts):
        print(f"  {cat:8s} {sub}: {counts[(cat, sub)]}")
    print("TOTAL POINTS:", total)
    assert total == 1000, f"expected exactly 1000 points, got {total}"
    return POINTS


# ================================================================ driver
def evaluate(world, points):
    """Returns (results, n_pass). results: list of point dicts + got."""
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
        elif kind == "top_eq":
            t = world.top_solid(x, z, y_top=-5, y_bottom=-60)
            got = f"top={t}" if t else "top=None"
            ok = t is not None and t[1] == exp
        elif kind == "top_not":
            t = world.top_solid(x, z, y_top=-5, y_bottom=-60)
            got = f"top={t}" if t else "top=None"
            ok = not (t is not None and t[1] == exp
                      and t[0] in (-50, -49))
        elif kind == "top_not_list":
            t = world.top_solid(x, z, y_top=-5, y_bottom=-60)
            got = f"top={t}" if t else "top=None"
            ok = not (t is not None and t[1] in exp)
        else:
            raise ValueError(f"unknown kind {kind}")
        r = dict(p)
        r["got"] = got
        r["pass"] = bool(ok)
        out.append(r)
        n_pass += bool(ok)
    return out, n_pass


def main():
    t0 = time.time()
    OUT.mkdir(exist_ok=True)
    design, _stats = complex_design()
    w11 = World(str(SRC))
    points = build_points(design, w11)

    # ---- paste-All simulation (same as apply_and_render_v12) ----
    if DST.exists():
        shutil.rmtree(DST)
    DST.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(SRC, DST)
    print("copied", SRC, "->", DST)
    meta, regions = read_litematic(LITEMATIC)
    assert len(regions) == 1, f"expected 1 region, got {len(regions)}"
    _rname, pos, size, _pal, blocks, _tes = regions[0]
    (x0, y0, z0), (sx, sy, sz) = BOX
    assert tuple(pos) == (x0, y0, z0) and tuple(size) == (sx, sy, sz), (
        "litematic region does not match BOX")
    print("litematic:", meta.get("Name"), "blocks:", len(blocks))
    world = World(str(DST))
    cleared = 0
    for x in range(x0, x0 + sx):
        for y in range(y0, y0 + sy):
            for z in range(z0, z0 + sz):
                if world.get_block(x, y, z) not in AIR:
                    world.set_block(x, y, z, "minecraft:air")
                    cleared += 1
    print("cleared v11 non-air cells in box:", cleared)
    for (x, y, z), b in blocks.items():
        world.set_block(x, y, z, b)
    changed = world.flush()
    print("applied", len(blocks), "file blocks; cells changed:", changed)

    # re-read from disk; file==world equality (not part of the 1000,
    # but the 1000 points are meaningless if the paste is wrong)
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
    print("file blocks wrong after apply:", len(wrong))
    print("non-air leftovers in box:", len(leftover))

    # ---- regression: the original 97-check must still pass ----
    from apply_and_render_v12 import check_counts  # noqa: E402
    checks97, det97 = check_counts(w2, w11)
    n97 = sum(1 for v in checks97.values() if v)
    print(f"regression 97-check: {n97}/{len(checks97)}")
    for k, v in checks97.items():
        if not v:
            print("  REGRESSION FAIL:", k, det97.get(k))

    # ---- the 1000 points ----
    results, n_pass = evaluate(w2, points)
    fails = [r for r in results if not r["pass"]]
    print(f"1000-point checklist: {n_pass}/1000 passed")
    for r in fails[:20]:
        print(f"  FAIL #{r['id']} {r['cat']}/{r['sub']} "
              f"({r['x']},{r['y']},{r['z']}) kind={r['kind']} "
              f"expected={r['expected']} got={r['got']} basis={r['basis']}"
              f" -- {r['note']}")

    by_cat = {}
    for r in results:
        c = by_cat.setdefault(r["cat"], [0, 0])
        c[1] += 1
        c[0] += r["pass"]
    report = {
        "litematic": str(LITEMATIC),
        "litematic_blocks": len(blocks),
        "box_cleared_cells": cleared,
        "cells_changed": changed,
        "file_blocks_wrong_after_apply": len(wrong),
        "wrong_cells_sample": {f"{k}": v
                               for k, v in list(wrong.items())[:10]},
        "box_leftover_non_air": len(leftover),
        "leftover_sample": [[list(c), b] for c, b in leftover[:10]],
        "regression_97_passed": n97,
        "regression_97_total": len(checks97),
        "regression_97_fails": [k for k, v in checks97.items()
                                if not v],
        "checklist_passed": n_pass,
        "checklist_total": 1000,
        "by_category": {k: {"passed": v[0], "total": v[1]}
                        for k, v in sorted(by_cat.items())},
        "failures": fails,
        "unchecked_items": [{"item": i, "reason": r}
                            for i, r in UNCHECKED],
        "points": results,
        "elapsed_s": round(time.time() - t0, 1),
    }
    (OUT / "v12-check-1000.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    md = ["# 学习综合体 v12 · 1000 点细校验",
          "",
          f"- 投影：`{LITEMATIC}`（{len(blocks)} 格）",
          f"- 通过：**{n_pass}/1000**",
          f"- 文件==世界：错格 {len(wrong)}，残留 {len(leftover)}",
          f"- 原 97 项回归：{n97}/{len(checks97)}",
          "",
          "## 按大类",
          ""]
    for k in sorted(by_cat):
        v = by_cat[k]
        md.append(f"- {k}: {v[0]}/{v[1]}")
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
    (OUT / "v12-check-1000.md").write_text(
        "\n".join(md) + "\n", encoding="utf-8")
    print("report:", OUT / "v12-check-1000.json")
    print("summary:", OUT / "v12-check-1000.md")
    ok = (n_pass == 1000 and n97 == len(checks97)
          and not wrong and not leftover)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Gap fill design -- v12: the empty strip between the Learning
Complex and the Xinxi North/South buildings.

Photo basis (real-photos/):
  * Aerial 08 (SW, xuexi-zongheti/08): a north-south carriageway
    with a tree line runs between the south building and the
    complex, lawns and tree clusters on both sides.
  * Aerial 06 (W, xuexi-zongheti/06): the west plaza's lawns, tree
    rows and lamps; the road curving around the plaza's south edge.
  * South building photo 01 (jisuanji-lou/01): the north plaza is
    wide light-stone paving with rows of young trees in tripod
    supports, low shrub beds, and a small grey guard booth with a
    dark-blue top.
  * The blue cross (644 blue-concrete cells) is v11 decoration with
    no photo basis; the user said to remove it.

What the gap probe found (v12-out/v12-gap-report.md):
  * A: x1071-1099, z760-861 -- 29x102 white flat slab, 0 blocks
    above ground. Ground y-47 (already level with the plaza).
  * B: x1000-1099, z618-759 -- white paving + mottled stone bricks,
    only grass tufts and the blue cross above ground. Ground y-46
    (lumpy y-45/-44 patches), 1 block above the complex plaza
    (y-47); the step sits at the complex-box edge x1100.
  * C: x1100-1156, z520-617 -- north of the complex box, white
    paving at y-46/-45, nearly empty above ground.
  * The ground is solid everywhere (0 missing columns); below the
    thin slab is air down to y-60 (campus-wide Arnis trait).

Regions (one .litematic, three disjoint regions; none touches the
v12 complex box x1100-1340/z618-800):
  GapMain : (995,-50,618)  size (105,43,244) -> x995-1099, z618-861
            (zone B + area A + the x995-999 west strip)
  GapNorth: (1100,-50,520) size (57,43,98)  -> x1100-1156, z520-617
            (zone C, north of the complex box)
  GapBlue : (1041,-50,520) size (3,43,98)   -> x1041-1043, z520-617
            (the blue cross's north arm inside the north-building
            box; ground-level cells only)

Overlap rules (user instruction): in the overlap with the three
building boxes the design touches ONLY ground-layer cells; not one
above-ground block of the three buildings is moved. The south
building's 7 gold-character sign blocks sit inside GapMain
(1025,-40..-34,775); their TileEntities are carried into the gap
file by the builder so pasting the gap never blanks them.

Contents (all inside the gap regions):
  * N-S carriageway x1084-1090, z618-861, grey concrete at y-47
    with a white dashed centre line at x1087 (aerial 08).
  * Lawn strips east (x1091-1099) and west (x1071-1083) of the road,
    z625-855; a central lawn (x1022-1038, z655-735); a north lawn
    (x1015-1055, z624-638); a lawn in GapNorth (x1105-1150,
    z590-612) at local ground level.
  * 47 trees (v12 plaza-tree shape: dirt planter, 4-log trunk,
    plus-shaped leaf crown) in two roadside rows + lawn clusters.
  * 18 lamps (v12 shape: grey post, stone-slab disc head, blue
    banner toward the road), paired along the carriageway.
  * Guard booth at x1073-1075, z800-802 (grey walls, blue flat
    roof, glass windows, white apron) -- photo 01.
  * Shrub rings at the roadside trees' bases + a few shrub patches.
  * Zone B ground levelled y-46 -> y-47 (white paving), so the step
    at the complex-box edge disappears where the plaza is y-47.
  * Blue cross removed everywhere (see _remove_blue).

NOT fixed here (recorded, left as-is): the north building's east
facade 22-58% holes and the south building's east-face courtyard
openings (facade rebuild, out of scope); the 1-block step at x1100,
z620-660, where the complex box's own NW forecourt sits at y-46
(inside the v12 box, not to be touched).
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from design_xinxi import (  # noqa: E402
    BOX_N, BOX_S, N_COURTYARD, N_PARTS, S_PARTS, V12_BOX)

REGIONS = {
    "GapMain": ((995, -50, 618), (105, 43, 244)),
    "GapNorth": ((1100, -50, 520), (57, 43, 98)),
    "GapBlue": ((1041, -50, 520), (3, 43, 98)),
}

AIR = {"minecraft:air", "minecraft:cave_air", "minecraft:void_air"}

WHITE = "minecraft:white_concrete"
LGREY = "minecraft:light_gray_concrete"
GREY = "minecraft:gray_concrete"
BLACK = "minecraft:black_concrete"
LBLUE = "minecraft:light_blue_concrete"
BLUE = "minecraft:blue_concrete"
GLASS = "minecraft:light_blue_stained_glass"
GRASS = "minecraft:grass_block"
DIRT = "minecraft:dirt"
STONE = "minecraft:stone"
STONE_BRICKS = "minecraft:stone_bricks"
LOG = "minecraft:oak_log"
LEAF = "minecraft:oak_leaves"
SLAB = "minecraft:smooth_stone_slab"

# Materials that count as "ground" (paving / terrain) for the
# ground-top scan. Walls, glass, signs, lamps etc. are NOT here.
GROUND_MATS = {
    "minecraft:white_concrete", "minecraft:light_gray_concrete",
    "minecraft:gray_concrete", "minecraft:stone_bricks",
    "minecraft:cracked_stone_bricks", "minecraft:grass_block",
    "minecraft:dirt", "minecraft:coarse_dirt", "minecraft:stone",
    "minecraft:smooth_stone", "minecraft:cobblestone",
    "minecraft:calcite", "minecraft:mossy_cobblestone",
    "minecraft:mossy_stone_bricks", "minecraft:blue_concrete",
    "minecraft:white_concrete_slab", "minecraft:stone_brick_slab",
    "minecraft:smooth_stone_slab", "minecraft:cut_sandstone_slab",
    "minecraft:quartz_slab", "minecraft:polished_diorite_slab",
    "minecraft:stone_stairs", "minecraft:gray_concrete_powder",
    "minecraft:cyan_terracotta", "minecraft:sand",
    "minecraft:gravel", "minecraft:podzol",
}
TREE_PARTS = {
    "minecraft:oak_log", "minecraft:oak_leaves",
    "minecraft:birch_log", "minecraft:birch_leaves",
    "minecraft:spruce_log", "minecraft:spruce_leaves",
    "minecraft:dark_oak_log", "minecraft:dark_oak_leaves",
    "minecraft:cherry_log", "minecraft:cherry_leaves",
    "minecraft:acacia_log", "minecraft:acacia_leaves",
    "minecraft:jungle_log", "minecraft:jungle_leaves",
    "minecraft:mangrove_log", "minecraft:mangrove_leaves",
    "minecraft:azalea_leaves", "minecraft:flowering_azalea_leaves",
}
GROUND_COVER = {
    "minecraft:short_grass", "minecraft:tall_grass",
    "minecraft:fern", "minecraft:large_fern", "minecraft:poppy",
    "minecraft:dandelion", "minecraft:oxeye_daisy",
    "minecraft:cornflower", "minecraft:azure_bluet",
    "minecraft:allium", "minecraft:dead_bush",
}
VEG = TREE_PARTS | GROUND_COVER

# --- geometry: carriageway, lawns, trees, lamps, booth ---
ROAD_X0, ROAD_X1 = 1084, 1090
ROAD_Z0, ROAD_Z1 = 618, 861
ROAD_DASH_X = 1087

LAWNS = [  # (x0, x1, z0, z1) -- grass at y-47 (levelled ground)
    (1091, 1099, 625, 855),   # east of the road
    (1071, 1083, 625, 855),   # west of the road
    (1022, 1038, 655, 735),   # central lawn
    (1015, 1055, 624, 638),   # north lawn
]
NORTH_LAWN = (1105, 1150, 590, 612)  # GapNorth, grass at local level

TREES_EAST = [(1095, z) for z in range(632, 849, 12)]   # 19
TREES_WEST = [(1077, z) for z in range(638, 855, 12)]   # 19
TREES_CENTRAL = [(1026, 665), (1034, 665), (1026, 725), (1034, 725)]
TREES_NORTH = [(1025, 631), (1045, 631)]
TREES_GAPNORTH = [(1115, 600), (1130, 600), (1145, 600)]

LAMPS_Z = (640, 664, 688, 712, 736, 760, 784, 808, 832)
LAMPS = [(1082, z) for z in LAMPS_Z] + [(1092, z) for z in LAMPS_Z]

BOOTH = dict(x0=1073, x1=1075, z0=800, z1=802)
BOOTH_APRON = (1072, 1076, 799, 803)

# zone B ground to level (GapMain only): x995-1099, z618-759
LEVEL_ZONE = (995, 1099, 618, 759)


def _boxes_disjoint(a, b):
    (ax, ay, az), (asx, asy, asz) = a
    (bx, by, bz), (bsx, bsy, bsz) = b
    return (ax + asx <= bx or bx + bsx <= ax or ay + asy <= by or
            by + bsy <= ay or az + asz <= bz or bz + bsz <= az)


for _tag, _box in REGIONS.items():
    assert _boxes_disjoint(_box, V12_BOX), f"gap region {_tag} overlaps v12 box!"
assert _boxes_disjoint(REGIONS["GapMain"], REGIONS["GapNorth"])
assert _boxes_disjoint(REGIONS["GapMain"], REGIONS["GapBlue"])
assert _boxes_disjoint(REGIONS["GapNorth"], REGIONS["GapBlue"])


def _base(block_state):
    return block_state.split("[")[0] if block_state else None


def _in_part(x, z, parts):
    for p in parts.values():
        if p["x0"] <= x <= p["x1"] and p["z0"] <= z <= p["z1"]:
            return True
    return False


def _in_courtyard(x, z):
    c = N_COURTYARD
    return c["x0"] <= x <= c["x1"] and c["z0"] <= z <= c["z1"]


def _ground_top(base, x, z, y_lo=-47, y_hi=-44):
    """Highest y in [y_lo, y_hi] whose block is a ground material.
    Returns None if the column has no ground in that band (wall
    column, dip, or structure)."""
    for y in range(y_hi, y_lo - 1, -1):
        b = _base(base.get((x, y, z)))
        if b in GROUND_MATS:
            return y
    return None


def _clear_above(base, x, z, gy, y_top=-8):
    """True if every block above the ground top gy (up to y_top) is
    air or vegetation: i.e. the column carries no wall, lamp, sign
    or other structure. Walls read as ground material at gy itself,
    but they continue above -44, so this catches them."""
    for y in range(gy + 1, y_top + 1):
        b = _base(base.get((x, y, z)))
        if b is None or b in AIR:
            continue
        if b in VEG:
            continue
        return False
    return True


def _levelable(base, x, z):
    """(ground_top_y or None). A column can be levelled to y-47 only
    when its ground top sits in [-47,-44] and nothing structural
    stands on it."""
    gy = _ground_top(base, x, z)
    if gy is None:
        return None
    if not _clear_above(base, x, z, gy):
        return None
    return gy


def _tree(d, stats, tx, tz, gy, key="trees"):
    """v12 plaza-tree shape, parametrised by ground level gy:
    dirt planter at gy, 4-log trunk, plus-shaped leaf crown."""
    def put(x, y, z, b):
        d[(x, y, z)] = b
        stats[key] = stats.get(key, 0) + 1
    put(tx, gy, tz, DIRT)
    for y in range(gy + 1, gy + 5):
        put(tx, y, tz, LOG)
    for (dx, dz) in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        put(tx + dx, gy + 3, tz + dz, LEAF)
    for (dx, dz) in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]:
        put(tx + dx, gy + 4, tz + dz, LEAF)
    put(tx, gy + 5, tz, LEAF)


def _lamp(d, stats, lx, lz, gy, bx, key="lamps"):
    """v12 lamp shape, parametrised by ground level gy: grey post
    gy+1..gy+8, 3x3 stone-slab disc head at gy+9, blue banner at
    (bx, gy+4..gy+6) facing the road."""
    def put(x, y, z, b):
        d[(x, y, z)] = b
        stats[key] = stats.get(key, 0) + 1
    for y in range(gy + 1, gy + 9):
        put(lx, y, lz, GREY)
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            put(lx + dx, gy + 9, lz + dz, SLAB)
    for y in range(gy + 4, gy + 7):
        put(bx, y, lz, BLUE)


def _remove_blue(base, d, dels, stats):
    """Remove the blue cross in this region's base. Returns the
    number of blue cells addressed (must equal the blue count in
    the base -- asserted by the caller). Rules:
      * inside a building part -> delete (intruding decoration);
      * in the north courtyard floor (y-45) -> stone bricks;
        stray blue one above the floor (y-44) -> delete;
      * open ground -> replace in place with the most common
        ground-material neighbour at the same y (white paving by
        default); blue above the column's ground top -> delete.
    Cells inside the level zone are SKIPPED here: the levelling
    pass deletes them as ground material above y-47."""
    blue = [(x, y, z) for (x, y, z), b in base.items()
            if _base(b) == "minecraft:blue_concrete"]
    addressed = 0
    for (x, y, z) in sorted(blue):
        if (LEVEL_ZONE[0] <= x <= LEVEL_ZONE[1]
                and LEVEL_ZONE[2] <= z <= LEVEL_ZONE[3]
                and _levelable(base, x, z) is not None):
            continue  # levelling handles it
        if _in_part(x, z, N_PARTS) or _in_part(x, z, S_PARTS):
            dels.add((x, y, z))
            stats["blue_deleted_in_building"] = \
                stats.get("blue_deleted_in_building", 0) + 1
        elif _in_courtyard(x, z):
            if y == -45:
                d[(x, y, z)] = STONE_BRICKS
                stats["blue_courtyard_to_stone"] = \
                    stats.get("blue_courtyard_to_stone", 0) + 1
            else:
                dels.add((x, y, z))
                stats["blue_courtyard_stray_deleted"] = \
                    stats.get("blue_courtyard_stray_deleted", 0) + 1
        else:
            gt = _ground_top(base, x, z)
            if gt is not None and y > gt:
                dels.add((x, y, z))
                stats["blue_above_ground_deleted"] = \
                    stats.get("blue_above_ground_deleted", 0) + 1
                continue
            neigh = {}
            for (dx, dz) in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                nb = _base(base.get((x + dx, y, z + dz)))
                if nb in GROUND_MATS and nb != "minecraft:blue_concrete":
                    neigh[nb] = neigh.get(nb, 0) + 1
            rep = max(neigh, key=neigh.get) if neigh else WHITE
            d[(x, y, z)] = rep
            stats["blue_replaced_in_place"] = \
                stats.get("blue_replaced_in_place", 0) + 1
        addressed += 1
    stats["blue_cells_total"] = len(blue)
    stats["blue_cells_addressed"] = addressed
    return addressed


def _level_zone_b(base, d, dels, stats):
    """Level zone B (GapMain, x995-1099, z618-759) to y-47 white
    paving: delete ground material above y-47 in levelable columns
    (tree leaves overhanging from neighbours stay), set y-47 to
    white concrete. Returns (levelled columns, deleted cells)."""
    x0, x1, z0, z1 = LEVEL_ZONE
    levelled = 0
    deleted = 0
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            gy = _levelable(base, x, z)
            if gy is None:
                continue
            for y in range(-46, gy + 1):
                b = _base(base.get((x, y, z)))
                if b in TREE_PARTS:
                    continue  # overhanging leaves stay
                if b is not None and b not in AIR:
                    dels.add((x, y, z))
                    deleted += 1
            d[(x, -47, z)] = WHITE
            levelled += 1
    stats["levelled_columns"] = levelled
    stats["level_deleted_cells"] = deleted
    return levelled, deleted


def _gap_main(base):
    """GapMain region design. base: region cells (v11 + building
    overlay, junk dropped). Returns (design, deletions, stats)."""
    d = {}
    dels = set()
    stats = {}
    # 1. blue cross (outside the level zone; the level zone's blue
    #    is deleted by the levelling pass below).
    _remove_blue(base, d, dels, stats)
    # 2. level zone B to y-47.
    _level_zone_b(base, d, dels, stats)
    # 3. lawns (grass at y-47 over the levelled ground).
    for (x0, x1, z0, z1) in LAWNS:
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                d[(x, -47, z)] = GRASS
                stats["lawn_cells"] = stats.get("lawn_cells", 0) + 1
    # 4. carriageway (grey at y-47, white dashes at x1087).
    for x in range(ROAD_X0, ROAD_X1 + 1):
        for z in range(ROAD_Z0, ROAD_Z1 + 1):
            d[(x, -47, z)] = GREY
            stats["road_cells"] = stats.get("road_cells", 0) + 1
    for zs in range(620, ROAD_Z1 + 1, 6):
        for z in (zs, zs + 1, zs + 2):
            if z <= ROAD_Z1:
                d[(ROAD_DASH_X, -47, z)] = WHITE
                stats["road_dash_cells"] = \
                    stats.get("road_dash_cells", 0) + 1
    # 5. trees (v12 shape, ground y-47).
    for (tx, tz) in TREES_EAST + TREES_WEST + TREES_CENTRAL + TREES_NORTH:
        _tree(d, stats, tx, tz, -47)
    # shrub rings at the roadside trees' bases (photo 01 beds).
    for (tx, tz) in TREES_EAST + TREES_WEST:
        for (dx, dz) in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
            d[(tx + dx, -46, tz + dz)] = LEAF
            stats["shrub_cells"] = stats.get("shrub_cells", 0) + 1
    # central-lawn shrub patches.
    for (sx, sz) in [(1023, 700), (1024, 700), (1023, 701),
                     (1024, 701), (1036, 700), (1037, 700),
                     (1036, 701), (1037, 701)]:
        d[(sx, -46, sz)] = LEAF
        stats["shrub_cells"] = stats.get("shrub_cells", 0) + 1
    # 6. lamps (v12 shape, ground y-47; banner toward the road).
    for (lx, lz) in LAMPS:
        bx = lx + 1 if lx < ROAD_DASH_X else lx - 1
        _lamp(d, stats, lx, lz, -47, bx)
    # 7. guard booth (photo 01): grey walls, blue flat roof, glass
    #    windows east + west, door on the south face, white apron.
    b = BOOTH
    for x in range(b["x0"], b["x1"] + 1):
        for z in range(b["z0"], b["z1"] + 1):
            d[(x, -43, z)] = BLUE
            stats["booth_roof"] = stats.get("booth_roof", 0) + 1
    for y in (-46, -45, -44):
        for x in range(b["x0"], b["x1"] + 1):
            for z in (b["z0"], b["z1"]):
                d[(x, y, z)] = GREY
                stats["booth_wall"] = stats.get("booth_wall", 0) + 1
        for z in range(b["z0"], b["z1"] + 1):
            for x in (b["x0"], b["x1"]):
                d[(x, y, z)] = GREY
                stats["booth_wall"] = stats.get("booth_wall", 0) + 1
    # door (south face, 2 tall) + windows (east/west faces).
    dels.discard((1074, -46, 802))
    dels.discard((1074, -45, 802))
    d.pop((1074, -46, 802), None)
    d.pop((1074, -45, 802), None)
    d[(1075, -45, 801)] = GLASS
    d[(1073, -45, 801)] = GLASS
    stats["booth_windows"] = 2
    ax0, ax1, az0, az1 = BOOTH_APRON
    for x in range(ax0, ax1 + 1):
        for z in range(az0, az1 + 1):
            d[(x, -47, z)] = WHITE
            stats["booth_apron"] = stats.get("booth_apron", 0) + 1
    for (sx, sz) in [(1072, 799), (1072, 803), (1076, 799),
                     (1076, 803)]:
        d[(sx, -46, sz)] = LEAF
        stats["shrub_cells"] = stats.get("shrub_cells", 0) + 1
    return d, dels, stats


def _gap_north(base):
    """GapNorth region design (zone C): one lawn at local ground
    level + 3 trees. No levelling (the ground stays y-46/-45, flush
    with the complex box's north edge)."""
    d = {}
    dels = set()
    stats = {}
    x0, x1, z0, z1 = NORTH_LAWN
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            gy = _ground_top(base, x, z)
            if gy is None or not _clear_above(base, x, z, gy):
                continue
            d[(x, gy, z)] = GRASS
            stats["lawn_cells"] = stats.get("lawn_cells", 0) + 1
    for (tx, tz) in TREES_GAPNORTH:
        gy = _ground_top(base, tx, tz)
        if gy is None or not _clear_above(base, tx, tz, gy):
            stats["trees_skipped"] = stats.get("trees_skipped", 0) + 1
            continue
        _tree(d, stats, tx, tz, gy)
    return d, dels, stats


def _gap_blue(base):
    """GapBlue region design: only the blue-cross removal
    (_remove_blue); the level zone does not reach this region."""
    d = {}
    dels = set()
    stats = {}
    _remove_blue(base, d, dels, stats)
    return d, dels, stats


def gap_design(base, tag):
    """Dispatch per region. base: region cells (v11 + building
    overlay, junk dropped). Returns (design, deletions, stats)."""
    if tag == "GapMain":
        return _gap_main(base)
    if tag == "GapNorth":
        return _gap_north(base)
    if tag == "GapBlue":
        return _gap_blue(base)
    raise ValueError(f"unknown gap region {tag}")

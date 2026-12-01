#!/usr/bin/env python3
"""Information Building (north / south) fix design -- v12 neighbours.

Two twin 5-floor teaching buildings west of the Learning Complex,
checked against the real photos in real-photos/jisuanji-lou/ (south)
and real-photos/dianzi-xinxi-lou/ (north) + the Facebook night aerial
(1:58, Electronic Information Institute).

What the photos say (and v11 gets wrong):
  * Facade: dark-grey tile grid with dark vertical slots + glass
    sections, ~5 floors, flat roof. v11 built them WHITE /
    light-grey with Arnis mixed materials (white concrete, calcite,
    cyan terracotta slots, polished andesite). The pattern (slots,
    window rhythm, floor bands) is already there; only the palette
    is wrong. Fix = palette swap on the shell, pattern preserved.
  * North building east block is 2 floors too tall in v11 (roof
    y-20 vs y-29 everywhere else); the dusk aerial shows a level
    roofline. Fix = cut it down to y-29.
  * North building west-wing... east-block roof has a long glass
    skylight strip (dusk aerial 01 + video 1:58 "left wing" = east
    block seen from the south approach). Missing in v11. Fix = add
    the strip on the east-block roof.
  * South building ring is OPEN on the east in v11 (SE corner
    x1044-1070, z808-852 is bare paving); the dusk aerial shows a
    closed ring. Fix = build the missing east bar.
  * South courtyard has no glass atrium roof in v11 (the 94 black
    glass cells at y-31/-30 are the south bar's courtyard windows,
    not a roof); the aerial shows a glass-roofed central atrium
    with X-braced corridor. Fix = glass roof + iron-bar cross.
  * Gold vertical characters "Information Building (South)" on the
    south building's north face (both Wikimedia ground photos).
    Missing in v11 (zero gold/yellow blocks). Fix = 7 stacked wall
    signs, one character each, yellow text, on the solid part of
    the north face (x1025; the photo position x~1013 is open void
    in v11, so the signs sit on the nearest solid pier).
  * No gold characters are claimed for the north building: no
    ground photo of it exists, so its name board is UNCHECKED.
  * South roof is blue-grey flat ("blue flat roof", dusk aerial 03);
    north roof is light grey (aerial 01). Fix = south roof tops to
    light-blue concrete, north roof kept light grey.
  * Both front plazas have young trees in rows in the photos; v11
    has none. Fix = add plaza trees (v12 plaza-tree shape).
  * South building 1-floor roof step (north-bar east + east stub
    at y-31 vs y-27 elsewhere): LEFT AS-IS. The aerials hint at a
    level roof but also show a lower east section; not directly
    determined, so not changed. Recorded as an open question.

Boxes (must stay clear of the v12 Learning-Complex box
x1100-1340, z618-800 -- both boxes end at x1099, so they are
disjoint by construction; asserted in build/check):
  NORTH: (1000,-50,520) size (100,36,98)  -> x1000-1099, z520-617
  SOUTH: (970,-50,760)  size (130,36,101) -> x970-1099, z760-860

Method (mirrors build_full_v12.py): copy the v11 cells in each box,
drop Arnis junk, apply the palette swap + additions + deletions,
write one full-volume .litematic per building (paste-All replaces
v11 exactly inside the box, nothing outside it).
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from design_v12 import JUNK_BLOCKS  # noqa: E402

BOX_N = ((1000, -50, 520), (100, 36, 98))
BOX_S = ((970, -50, 760), (130, 36, 101))
V12_BOX = ((1100, -50, 618), (241, 43, 183))

AIR = {"minecraft:air", "minecraft:cave_air", "minecraft:void_air"}

GREY = "minecraft:gray_concrete"          # photo base tile, mid-grey
BLACK = "minecraft:black_concrete"         # vertical slots / floor lines
LGREY = "minecraft:light_gray_concrete"    # north roof (kept)
LBLUE = "minecraft:light_blue_concrete"    # south roof, "blue flat roof"
GLASS = "minecraft:light_blue_stained_glass"   # curtain-wall glass
GLASS_L = "minecraft:light_gray_stained_glass"  # skylight / atrium glass
IRON = "minecraft:iron_bars"               # atrium X-bracing
STONE = "minecraft:smooth_stone"           # floor slabs (kept pattern)
LOG = "minecraft:oak_log"
LEAF = "minecraft:oak_leaves"
DIRT = "minecraft:dirt"
GRASS = "minecraft:grass_block"
SIGN = "minecraft:oak_wall_sign"

# v11 palette -> photo palette (shell cells only). Glass, black and
# grey are already right and are kept; everything pale / Arnis-mixed
# becomes the mid-grey tile.
RECOLOR = {
    "minecraft:white_concrete": GREY,
    "minecraft:light_gray_concrete": GREY,
    "minecraft:stone_bricks": GREY,
    "minecraft:smooth_stone": GREY,
    "minecraft:polished_andesite": GREY,
    "minecraft:calcite": GREY,
    "minecraft:cyan_terracotta": BLACK,    # v11 slot stripes (cyan) -> dark slots
    "minecraft:brown_terracotta": GREY,
    "minecraft:quartz_slab": GREY,
    "minecraft:cut_sandstone_slab": GREY,
    "minecraft:smooth_sandstone": GREY,
    "minecraft:polished_diorite_slab": GREY,
    "minecraft:white_concrete_slab": GREY,
    "minecraft:smooth_quartz_slab": GREY,
    "minecraft:stone_stairs": GREY,
    "minecraft:spruce_trapdoor": GREY,
}

# Floor-line levels (photo: 5 floors, lines every ~4 blocks from the
# ground floor up). Painted black on the shell at these y.
FLOOR_LINES = (-44, -40, -36, -32, -28)
# Slot columns: every 6th column along a face (photo rhythm ~6-8 m).
SLOT_STEP = 6

# ---- north building parts (probed from the v11 world) ----
N_PARTS = {
    "north_bar": dict(x0=1014, x1=1090, z0=536, z1=556, roof=-29),
    "west_wing": dict(x0=1014, x1=1034, z0=556, z1=608, roof=-29),
    # east_block is 2 floors too tall in v11 (roof -20); target -29.
    "east_block": dict(x0=1046, x1=1097, z0=580, z1=608, roof=-20,
                       target_roof=-29),
}
N_COURTYARD = dict(x0=1035, x1=1045, z0=556, z1=608)  # open, floor y-45
# glass curtain sections (read off the dusk aerial 01 + video 1:58)
N_GLASS = [
    # north bar north face, big lit-glass section
    dict(x0=1050, x1=1075, y0=-44, y1=-30, z=536, face="N"),
    # east block east face
    dict(x0=1097, x1=1097, y0=-44, y1=-30, z0=585, z1=600, face="E"),
    # east block south face, the big glass curtain over the plaza
    dict(x0=1055, x1=1085, y0=-44, y1=-30, z=608, face="S"),
]
# long glass skylight strip on the east-block roof (aerial 01; the
# video's "left wing" is the east block seen from the south).
N_SKYLIGHT = dict(x0=1055, x1=1090, z0=586, z1=594, y=-29)
# front plaza trees (aerial 01: rows of young trees + lawn rectangles
# south of the building, z609-640; the box ends at z617, so the two
# rows sit at z611/z615, leaves staying inside the box)
N_TREES = [(1024, 611), (1044, 611), (1064, 611), (1084, 611),
           (1024, 615), (1044, 615), (1064, 615), (1084, 615)]
N_TREE_GROUND_Y = -49

# ---- south building parts (probed from the v11 world) ----
S_PARTS = {
    "north_bar": dict(x0=984, x1=1070, z0=776, z1=792, roof=-27),
    "west_wing": dict(x0=984, x1=1006, z0=792, z1=852, roof=-27),
    "south_bar": dict(x0=984, x1=1044, z0=828, z1=852, roof=-27),
    # east stub is 1 floor low (roof -31); left as-is (see header).
    "east_stub": dict(x0=1018, x1=1070, z0=796, z1=808, roof=-31),
    # MISSING in v11: the east bar that closes the ring (aerial 03).
    "east_bar": dict(x0=1044, x1=1070, z0=808, z1=852, roof=-27,
                     new=True),
}
S_COURTYARD = dict(x0=1006, x1=1044, z0=808, z1=828)  # glass atrium roof
# glass curtain sections (Wikimedia ground photos 01/02)
S_GLASS = [
    # north face, big glass section middle-right
    dict(x0=1036, x1=1062, y0=-44, y1=-28, z=776, face="N"),
    # east face
    dict(x0=1070, x1=1070, y0=-44, y1=-28, z0=800, z1=828, face="E"),
]
# gold vertical characters on the north face (photo 01/02): 7 stacked
# wall signs, one character each, yellow text, facing north.
S_SIGN_X = 1025
S_SIGN_Z = 775          # attached to the north face at z776
S_SIGN_Y0 = -40         # 7 signs: y-40 .. -34
S_SIGN_CHARS = list("信息楼（南楼）")
# front plaza trees (photos 01/02: young trees in rows + lawn, north
# of the building, z740-776; the box starts at z760, so the two rows
# sit at z764/z772, leaves staying inside the box)
S_TREES = [(1000, 764), (1020, 764), (1040, 764), (1060, 764),
           (1000, 772), (1020, 772), (1040, 772), (1060, 772)]
S_TREE_GROUND_Y = -49


def _boxes_disjoint(a, b):
    (ax, ay, az), (asx, asy, asz) = a
    (bx, by, bz), (bsx, bsy, bsz) = b
    return (ax + asx <= bx or bx + bsx <= ax or ay + asy <= by or
            by + bsy <= ay or az + asz <= bz or bz + bsz <= az)


assert _boxes_disjoint(BOX_N, V12_BOX), "north box overlaps v12 box!"
assert _boxes_disjoint(BOX_S, V12_BOX), "south box overlaps v12 box!"


def _in_part(x, z, part):
    return part["x0"] <= x <= part["x1"] and part["z0"] <= z <= part["z1"]


def _perimeter(x, z, part):
    return (x in (part["x0"], part["x1"]) or
            z in (part["z0"], part["z1"]))


def _is_slot_along_face(x, z, part):
    """True if (x,z) is a slot column on the part's perimeter: every
    6th column along the long dimension of the face it sits on."""
    if z in (part["z0"], part["z1"]):      # N/S face: slots along x
        return (x - part["x0"]) % SLOT_STEP == 0
    if x in (part["x0"], part["x1"]):      # E/W face: slots along z
        return (z - part["z0"]) % SLOT_STEP == 0
    return False


def _glass_at(x, y, z, glass_rects):
    for g in glass_rects:
        if g["face"] in ("N", "S"):
            if g["x0"] <= x <= g["x1"] and g["y0"] <= y <= g["y1"] \
                    and z == g["z"]:
                return True
        else:
            if g["z0"] <= z <= g["z1"] and g["y0"] <= y <= g["y1"] \
                    and x == g["x0"]:
                return True
    return False


def _tree_cells(d, stats, tx, tz, ground_y, key):
    """v12 plaza-tree shape: dirt planter, 3-log trunk, leaf ball."""
    def put(x, y, z, b):
        d[(x, y, z)] = b
        stats[key] = stats.get(key, 0) + 1
    put(tx, ground_y + 1, tz, DIRT)
    for dy in (2, 3, 4):
        put(tx, ground_y + dy, tz, LOG)
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            put(tx + dx, ground_y + 5, tz + dz, LEAF)
    put(tx, ground_y + 6, tz, LEAF)


def _shell_cells(world, box, parts):
    """All non-air cells of the building shell in the box: cells in
    the parts' footprints, y-47..roof, whose block is a wall/floor
    material (not ground, not vegetation, not junk). Returns dict
    (x,y,z) -> full state string. Interior floor slabs are included
    (their perimeter edges are the visible floor lines); courtyard
    floors (y<=-46) are excluded."""
    (x0, y0, z0), (sx, sy, sz) = box
    out = {}
    for x in range(x0, x0 + sx):
        for y in range(y0, y0 + sy):
            for z in range(z0, z0 + sz):
                if y < -47:
                    continue
                part = None
                for p in parts.values():
                    if _in_part(x, z, p):
                        part = p
                        break
                if part is None:
                    continue
                if y > part["roof"]:
                    continue
                b = world.get_block_state(x, y, z)
                if not b or b in AIR:
                    continue
                base = b.split("[")[0]
                if base in JUNK_BLOCKS or b in JUNK_BLOCKS:
                    continue
                out[(x, y, z)] = b
    return out


def _recolor_shell(cells, parts, glass_rects, roof_top_color):
    """Apply the photo palette to the shell cells. Returns
    (design_dict, stats). Glass sections replace the wall; floor
    lines and slot columns go dark; roof-top cells take the roof
    color; everything else pale becomes the mid-grey tile."""
    d = {}
    stats = {}
    for (x, y, z), b in cells.items():
        base = b.split("[")[0]
        part = None
        for p in parts.values():
            if _in_part(x, z, p):
                part = p
                break
        if part is None:
            continue
        # roof-top cell of its column? (topmost shell cell in column)
        # -- handled by the caller via roof set; here: y == roof
        if y == part["roof"]:
            d[(x, y, z)] = roof_top_color
            stats["roof_cells"] = stats.get("roof_cells", 0) + 1
            continue
        if _glass_at(x, y, z, glass_rects):
            d[(x, y, z)] = GLASS
            stats["glass_cells"] = stats.get("glass_cells", 0) + 1
            continue
        if y in FLOOR_LINES and _perimeter(x, z, part):
            d[(x, y, z)] = BLACK
            stats["floor_line_cells"] = stats.get("floor_line_cells", 0) + 1
            continue
        if _perimeter(x, z, part) and _is_slot_along_face(x, z, part):
            d[(x, y, z)] = BLACK
            stats["slot_cells"] = stats.get("slot_cells", 0) + 1
            continue
        if base in RECOLOR:
            d[(x, y, z)] = RECOLOR[base]
            stats["recolored_cells"] = stats.get("recolored_cells", 0) + 1
        # glass / black / grey / iron / doors etc. stay as they are
    return d, stats


def _bay_recolor(d, stats, world, zones, key):
    """Recolor the projecting entrance bays / base plinths that lie
    OUTSIDE the parts' footprints, so the main shell recolor never
    touched them. Each zone is (x0, x1, z0, z1). Only the facade
    band y-46..-30 is touched (ground y<=-47, paving and the roof
    at y-29 stay as v11); glass is turned to the facade's
    light-blue glass, pale wall concrete to mid-grey. Trees are
    added after this step, so they overwrite any bay cell they sit
    on. `key` is the stats key for the wall cells."""
    for (x0, x1, z0, z1) in zones:
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                for y in range(-46, -29):
                    b = world.get_block(x, y, z)
                    if b in ("minecraft:white_concrete",
                             "minecraft:light_gray_concrete"):
                        d[(x, y, z)] = GREY
                        stats[key] = stats.get(key, 0) + 1
                    elif b == "minecraft:light_gray_stained_glass":
                        d[(x, y, z)] = GLASS
                        stats[key + "_glass"] = \
                            stats.get(key + "_glass", 0) + 1


def _build_east_bar(d, stats):
    """South building's missing east bar (x1044-1070, z808-852):
    perimeter walls in the final palette, floor slabs at the south
    building's levels, flat roof at y-27. Hollow inside."""
    p = S_PARTS["east_bar"]
    x0, x1, z0, z1, roof = p["x0"], p["x1"], p["z0"], p["z1"], p["roof"]

    def put(x, y, z, b, key="east_bar_cells"):
        d[(x, y, z)] = b
        stats[key] = stats.get(key, 0) + 1

    # floor slabs (match the south building: -46, -40, -36, -31)
    for fy in (-46, -40, -36, -31):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                put(x, fy, z, STONE)
    # perimeter walls y-47..-28
    for y in range(-47, -27):
        for x in range(x0, x1 + 1):
            for z in (z0, z1):
                _wall_cell(d, stats, x, y, z, p, "east_bar_wall")
        for z in range(z0, z1 + 1):
            for x in (x0, x1):
                _wall_cell(d, stats, x, y, z, p, "east_bar_wall")
    # glass sections on the courtyard face (x1044) and east face
    for y in range(-44, -27):
        for z in range(812, 848, 4):
            put(x0, y, z, GLASS, "east_bar_glass")
        for z in range(812, 848, 4):
            put(x1, y, z, GLASS, "east_bar_glass")
    # flat roof at y-27 (blue-grey, like the rest of the south roof)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            put(x, roof, z, LBLUE, "east_bar_roof")


def _wall_cell(d, stats, x, y, z, part, key):
    """One perimeter wall cell of a new bar, in the final palette."""
    if y in FLOOR_LINES:
        d[(x, y, z)] = BLACK
    elif _is_slot_along_face(x, z, part):
        d[(x, y, z)] = BLACK
    else:
        d[(x, y, z)] = GREY
    stats[key] = stats.get(key, 0) + 1


def _atrium_roof(d, stats):
    """South courtyard glass atrium roof (aerial 03): glass over the
    courtyard at y-28 with a grey frame grid every 4 blocks and an
    iron-bar X cross in the middle (the X-braced corridor)."""
    c = S_COURTYARD
    for x in range(c["x0"], c["x1"] + 1):
        for z in range(c["z0"], c["z1"] + 1):
            if (x - c["x0"]) % 4 == 0 or (z - c["z0"]) % 4 == 0:
                d[(x, -28, z)] = GREY
                stats["atrium_frame"] = stats.get("atrium_frame", 0) + 1
            else:
                d[(x, -28, z)] = GLASS_L
                stats["atrium_glass"] = stats.get("atrium_glass", 0) + 1
    # X-brace: iron bars along both diagonals at y-29 (just under
    # the glass), the corridor's diagonal bracing.
    cx0, cx1, cz0, cz1 = c["x0"], c["x1"], c["z0"], c["z1"]
    n = min(cx1 - cx0, cz1 - cz0)
    for i in range(0, n + 1, 2):
        d[(cx0 + i, -29, cz0 + i)] = IRON
        d[(cx0 + i, -29, cz1 - i)] = IRON
        stats["atrium_brace"] = stats.get("atrium_brace", 0) + 2


def _roof_plant(d, stats, box_key):
    """AC plant boxes on the roofs (both aerials show roof plant)."""
    units = {
        "N": [((1060, -28, 545), (3, 2, 3)), ((1080, -28, 600), (3, 2, 3))],
        "S": [((1010, -26, 784), (4, 2, 3)), ((1040, -26, 840), (4, 2, 3))],
    }[box_key]
    for (ux, uy, uz), (dx, dy, dz) in units:
        for x in range(ux, ux + dx):
            for y in range(uy, uy + dy):
                for z in range(uz, uz + dz):
                    d[(x, y, z)] = GREY
                    stats["roof_plant"] = stats.get("roof_plant", 0) + 1


def north_design(world):
    """North building fix. Returns (design_dict, deletions, stats)."""
    stats = {}
    cells = _shell_cells(world, BOX_N, N_PARTS)
    stats["shell_cells_read"] = len(cells)
    d, st = _recolor_shell(cells, N_PARTS, N_GLASS, LGREY)
    stats.update(st)
    # Projecting entrance bays / base plinths outside the parts
    # (north face z533-535, west face x1011-1013, south glass bays
    # z609-611, east face x1098-1099 -- x1100+ is the v12 box and
    # is never touched). Without this the south faces read white.
    _bay_recolor(d, stats, world, (
        (1014, 1097, 533, 535), (1011, 1013, 536, 608),
        (1046, 1097, 609, 611), (1014, 1034, 609, 611),
        (1098, 1099, 580, 608)), "bay_cells")
    dels = set()
    # East block: cut the 2 extra floors (y-28..-20) so its roof
    # lands at y-29 like the rest of the building. The old roof
    # also carries a 2-block parapet rim (calcite y-19, quartz slab
    # y-18) at its perimeter, so the cut runs to y-16 -- otherwise
    # the rim floats above the new roof. The -31 slab stays as the
    # top floor; new roof slab at -29.
    eb = N_PARTS["east_block"]
    for x in range(eb["x0"], eb["x1"] + 1):
        for y in range(-28, -15):
            for z in range(eb["z0"], eb["z1"] + 1):
                dels.add((x, y, z))
    # The recolor above also wrote cells in the cut range; drop
    # them from the design dict so the builder's deletion actually
    # removes them (design wins over deletions in the builder).
    for k in [k for k in d if k in dels]:
        del d[k]
    for x in range(eb["x0"], eb["x1"] + 1):
        for z in range(eb["z0"], eb["z1"] + 1):
            d[(x, -29, z)] = LGREY
            stats["east_block_new_roof"] = \
                stats.get("east_block_new_roof", 0) + 1
    stats["east_block_cut_cells"] = len(dels)
    # Skylight strip on the east-block roof (glass in the roof layer).
    sk = N_SKYLIGHT
    for x in range(sk["x0"], sk["x1"] + 1):
        for z in range(sk["z0"], sk["z1"] + 1):
            d[(x, sk["y"], z)] = GLASS_L
            stats["skylight_cells"] = stats.get("skylight_cells", 0) + 1
    # Front plaza trees.
    for (tx, tz) in N_TREES:
        _tree_cells(d, stats, tx, tz, N_TREE_GROUND_Y, "plaza_trees")
    _roof_plant(d, stats, "N")
    return d, dels, stats


def south_design(world):
    """South building fix. Returns (design_dict, deletions, stats)."""
    stats = {}
    cells = _shell_cells(world, BOX_S, S_PARTS)
    stats["shell_cells_read"] = len(cells)
    parts = {k: v for k, v in S_PARTS.items() if k != "east_bar"}
    d, st = _recolor_shell(cells, parts, S_GLASS, LBLUE)
    stats.update(st)
    # Projecting entrance bays / base plinths outside the parts
    # (north face z773-775, west face x981-983, south face
    # z853-855). The east face has no bay.
    _bay_recolor(d, stats, world, (
        (984, 1070, 773, 775), (981, 983, 776, 852),
        (984, 1070, 853, 855)), "bay_cells")
    dels = set()  # south: no deletions (heights left as-is, see header)
    _build_east_bar(d, stats)
    _atrium_roof(d, stats)
    # The north bar's east portion (x1020+) and the east stub roof
    # one floor lower (y-31) than the rest of the building (y-27).
    # _recolor_shell only paints a part's declared roof level, so
    # these -31 roof slabs stayed grey; the dusk aerial shows one
    # blue flat roof across the whole building, so paint the actual
    # roof slabs (light-grey concrete at y-31) blue too.
    for (x0, x1, z0, z1) in ((1020, 1064, 776, 792),
                             (1018, 1070, 796, 808)):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if world.get_block(x, -31, z) == LGREY:
                    d[(x, -31, z)] = LBLUE
                    stats["east_step_roof_cells"] = \
                        stats.get("east_step_roof_cells", 0) + 1
    for (tx, tz) in S_TREES:
        _tree_cells(d, stats, tx, tz, S_TREE_GROUND_Y, "plaza_trees")
    _roof_plant(d, stats, "S")
    # Gold vertical characters: 7 stacked wall signs on the north
    # face (design dict carries the block; the TileEntity text is
    # attached by the builder via sign_spec()).
    for i, _ch in enumerate(S_SIGN_CHARS):
        d[(S_SIGN_X, S_SIGN_Y0 - i, S_SIGN_Z)] = (
            SIGN + "[facing=north]")
    stats["sign_blocks"] = len(S_SIGN_CHARS)
    return d, dels, stats


def sign_spec():
    """South signs: one TileEntity per stacked sign. Returns a list
    of (pos, block, [char]) -- each sign shows a single character,
    top sign "信" down to "）", so the seven read top-to-bottom
    like the gold vertical characters in the photos."""
    out = []
    for i, ch in enumerate(S_SIGN_CHARS):
        pos = (S_SIGN_X, S_SIGN_Y0 - i, S_SIGN_Z)
        out.append((pos, SIGN + "[facing=north]", [ch]))
    return out

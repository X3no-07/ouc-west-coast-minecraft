#!/usr/bin/env python3
"""v12 design ROUND 3: learning complex rebuilt from the real photos.
Single source of truth for the AI redesign; the same dicts feed BOTH
outputs:
  * the .litematic projection file (build_full_v12.py), and
  * the v12-test world build on the PC (apply_and_render_v12.py).
So the projection and the verified world can never drift apart.

Reference photos (real-photos/xuexi-zongheti/, 2026-11-30):
- 01: west facade, Wikimedia Commons, Adam Sampson, 2023-04-26,
  5472x3648. Tower 73 blocks wide, 24 tall; glass slot x~840-1110
  (-> z691-705, 15 wide); stepped frames out to x~620-1440; narrow
  dark glass strips x~620-655 and ~1405-1440 (-> z678-679 and
  z718-719, 2 wide, full height); wings ~16 blocks each with ribs
  ~1.1 blocks apart; sign heart 116x112 px (-> ~6 blocks tall);
  red banner across the podium front. Measured 2026-12-01: the dark
  band under the tower overhang is only ~1-2 blocks tall (pixel rows
  y615-635 at the fin columns, mean brightness 12-43) with the light
  podium face below it (y640-695); the slot glass runs y~370-655.
- 02: portal close-up. Four stepped frames; glass curtain wall with
  ~9 vertical mullions and horizontal transoms about every 1.3
  blocks; glass canopy at the slot base with thin tie rods; the
  recess side wall (left) is near-black.
- 06/07/08: aerials. Main block 8 floors with central glass
  skylight (gray frame, grayish glass, NOT a bright blue pool);
  east face has its own central glass slot; the wings flanking the
  tower are ~half the tower height, light-gray finned, flat roofs,
  their upper blocks set back from the tower's west face; the west
  plaza is light paving with concentric rings, TWO long rectangular
  lawns ON the central axis (one east of the sign, one west), lamp
  posts with blue banners, young trees in rows along the edges;
  roads run along the plaza's north and south edges. NO photo shows
  a grand staircase on the EAST face (05, the only east view, shows
  the east base behind trees with no wide flight; 06/08 never show
  the east side; 07's east plaza is flat) -- the v12 east flight
  was invented and is REMOVED in round 3.

ROUND 3 (2026-12-01) -- fixes the 14 visual diffs the parent found
by comparing the v12 renders against the photos (the 38/38 cell
counts missed them). Every fix is verified BOTH by counting cells
AND by looking at the re-rendered iso + elevation images.
  A1. N/S glass band DELETED: the deep-blue band (y-16/-15, 190
      cells/face) was a misread -- aerial 08's "band" is only the
      roof-edge shadow / parapet line. Fins now run through y-16/-15
      to the cap.
  A2. Wings rebuilt (they were Arnis leftovers: dotted glass walls,
      gray concrete, holes, floating `light` blocks, roof junk).
      Footprints kept from v11/OSM; the tall bars' west faces are
      set back to x1160 (3 behind the tower face x1157) while the
      low podium bases stay at x1149 (flush with the tower podium
      front). North bar x1160-1188 z624-638 roof -23; north east bar
      x1246-1266 z634-654 roof -34; south west bar x1160-1186
      z758-780 roof -24; south east part x1188-1270 z764-780 roof
      -28. All finned (light-gray vertical ribs), flat light-gray
      roofs with a 1-row parapet, sparse slit windows. Sunken
      courtyards (north x1190-1236 z634-654, south x1188-1236
      z742-762) left open at ground level. The box is extended to
      z618-782 so the wings are inside the projection.
  B3. Glass hall band ADDED under the tower: the tower's finned
      face now runs y-32..-13; below it (y-35..-33, recessed 1 block
      to x1158) is a full-width dark glass band (black stained
      glass, gray transom at y-34) spanning z662-734 -- the
      ground-floor glass curtain you enter through from the terrace.
      It sits above the staircase top (y-36) so it is visible in
      the west elevation across the full width, not hidden behind
      the stairs like the old podium bay glass was.
  B4. East podium annex cleaned: the v11 annex (x1254-1258) was a
      patchwork (light-blue glass, gray squares, black bars, brown
      doors, floating `light` blocks). It is now solid quartz with
      a finned east face at x1258 and a clean terrace cap at y-36.
  C5. Skylight: glass shrunk to x1178-1222 z686-710 (was
      x1174-1226 z683-713), light-gray stained glass (was the v11
      bright blue pool), wide gray frame at y-12 (3-8 blocks) and
      gray curb at y-11 around the new opening; the old quartz
      curb ring is deleted.
  D6. West slot glass: mullions changed gray -> light-gray
      concrete (same rhythm: verticals every 2, horizontals every
      2) so the slot reads pale blue-gray, not a dark blue grid.
  D7. Dark side strips: gray -> black concrete (near-black, 2
      wide, full height, as in near view 02).
  D8. Canopy: kept at y-33 (3 above the terrace, the right height
      for a canopy); tie rods doubled to 6 pairs (z691/693/697/
      701/704/705) so they are visible.
  D9. Iso renderer: the recessed portal glass/frames/band are now
      drawn as an overlay (render_v11_iso4 `overlays`) so the
      west portal no longer renders as a white void in the iso
      views. The west elevation already showed the glass (raycast).
  E10. Plaza repaved: the whole plaza ground (x1110-1150 z660-740
      y-47) is now uniform light-gray concrete -- this clears the
      v11 smooth-stone joint grid (628 cells), stone-brick edging,
      stone/dirt corner, the road's north edge at z739-740 and the
      cyan terracotta bits. Rings kept; lawns moved to the two
      axis rectangles (west x1116-1127, east x1133-1140, z695-701);
      the south road (z741+) stays -- it is a real road bordering
      the plaza, not part of it.
  E11. Lamps: quartz pillar -> gray concrete post (reads as the
      gray column in photo 01, not a thin blue rod), head quartz
      slab -> smooth stone slab (gray disc), blue banner kept.
  F12. East staircase REMOVED (see above) + its doorway cut
      removed (the x1258 wall is restored). The small v11 stub
      stairs (stone, x1260-1268) stay -- they are small and no
      photo contradicts them.
  F13. East slot: same pale treatment as the west slot (mullions
      gray -> light-gray concrete); geometry unchanged.
  F14. Kept untouched: sign, tower fins, west staircase.

Geometry anchors (unchanged from v11/v12, verified by probe):
- podium face x1152 y-48..-36 z662-734; tower face x1157
  y-32..-12 (round 3: fins start at -32, band below) z662-734
  (roof slabs y-11/-10); portal axis z698.5;
  west plaza [1110,660,1150,740] paving top y-47; sign x1130;
  tower east wall x1253; tower south/north walls z736/z660;
  skylight glass now x1178-1222 z686-710 at y-14.
- full-volume box (round 3): x1110-1290, y-50..-8, z618-782
  (extended north/south to cover the wings).
"""
import math

Q = "minecraft:smooth_quartz"
QB = "minecraft:quartz_block"
QP = "minecraft:quartz_pillar"
BLUE = "minecraft:light_blue_stained_glass"
BLUE_DEEP = "minecraft:blue_stained_glass"
GREY = "minecraft:gray_concrete"
LGREY = "minecraft:light_gray_concrete"
BLACK = "minecraft:black_concrete"
BGLASS = "minecraft:black_stained_glass"
LGLASS = "minecraft:light_gray_stained_glass"
WHITE = "minecraft:white_concrete"
RED = "minecraft:red_concrete"
GLASS = "minecraft:glass"
IRON = "minecraft:iron_bars"
GLOW = "minecraft:glowstone"
DIRT = "minecraft:dirt"
LOG = "minecraft:oak_log"
LEAF = "minecraft:oak_leaves"
GRASS = "minecraft:grass_block"

PODIUM_X = 1152
TOWER_X = 1157
LEARN_Z = (662, 734)
PODIUM_Y = (-48, -36)
TOWER_Y = (-32, -12)   # round 3: fins start at -32 (band below, -35..-33)
PODIUM_BAY = (688, 708)
# portal steps, centred on z698.5 (pairs sum to 1397) -- ROUND 2 widths
PORTAL_A = (680, 716)   # face plane x1157, 37 wide
PORTAL_B = (683, 713)   # x1158, 31 wide
PORTAL_C = (686, 710)   # x1159, 25 wide
PORTAL_D = (689, 707)   # x1160, 19 wide (glass 15 inside: z691-705)
GLASS_Z = (691, 705)    # tower glass slot, 15 wide
STRIP_L = (678, 679)    # dark glass side strips (round 3: near-black)
STRIP_R = (718, 719)

# full-volume box (round 3): the whole complex + plaza + wings.
# Round 6 (2026-12-01): extended to cover the two ground fixes
# outside the building -- east to x1340 (Hao Hai Square), south to
# z800 (plaza-south strip), west to x1100 (the strip starts there).
BOX = ((1100, -50, 618), (241, 43, 183))  # origin, size (x,y,z)

# Arnis junk that is never structural and must not survive into the
# projection: invisible light blocks (render magenta), interior
# glowstone, roof clutter, stray doors/walls/plates, weed tufts.
# Applied to the v11 copy in build_full_v12 before the design lands.
JUNK_BLOCKS = {
    "minecraft:light", "minecraft:glowstone",
    "minecraft:daylight_detector", "minecraft:cauldron",
    "minecraft:barrel", "minecraft:blast_furnace",
    "minecraft:smoker", "minecraft:grindstone",
    "minecraft:end_rod", "minecraft:lightning_rod",
    "minecraft:iron_trapdoor", "minecraft:cobblestone_wall",
    "minecraft:stone_brick_wall", "minecraft:andesite_wall",
    "minecraft:stone_pressure_plate", "minecraft:iron_door",
    "minecraft:oak_door", "minecraft:short_grass",
    "minecraft:tall_grass", "minecraft:fern",
    "minecraft:oak_sapling",
    # flowers (round 6): Arnis weed tufts on the square / south
    # strip. Dropped with the other junk so a flower does not end up
    # sitting on the new paving.
    "minecraft:cornflower", "minecraft:oxeye_daisy",
    "minecraft:azure_bluet", "minecraft:orange_tulip",
    "minecraft:red_tulip", "minecraft:white_tulip",
    "minecraft:pink_tulip", "minecraft:allium",
    "minecraft:blue_orchid", "minecraft:lilac",
    "minecraft:rose_bush", "minecraft:peony",
    "minecraft:sunflower", "minecraft:lily_of_the_valley",
    "minecraft:torchflower", "minecraft:pitcher_plant",
    "minecraft:wither_rose", "minecraft:pink_petals",
    "minecraft:wildflowers",
}

# --- wing bars (round 3): (name, x0, x1, z0, z1, roof_y, old_west_x) ---
# old_west_x: the bar's v11 west edge, cleared above the base so the
# bar reads set back from the tower's west face (x1157 -> new x1160).
WING_BARS = [
    ("north_bar", 1160, 1188, 624, 638, -23, 1150),
    ("north_east_bar", 1246, 1266, 634, 654, -34, None),
    ("south_west_bar", 1160, 1186, 758, 780, -24, 1150),
    ("south_east_part", 1188, 1270, 764, 780, -28, None),
]
# --- wing bases: (name, x0, x1, z0, z1, courtyard (x0,x1,z0,z1)) ---
# Full footprints (probe H/I): the north wing runs z620-665, the
# south wing z737-780. The north base wraps the tower's north-west
# and north-east corners (z660-665); _build_base never overwrites
# the tower's own cells there (see the guard in its put()).
WING_BASES = [
    ("north_base", 1149, 1267, 620, 665, (1190, 1236, 634, 654)),
    ("south_base", 1149, 1270, 737, 780, (1188, 1236, 742, 762)),
]

# --- 6-row font for the plaza sign (rows top -> bottom) ---
FONT6 = {
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "#####"],
    "O": ["#####", "#...#", "#...#", "#...#", "#...#", "#####"],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "C": ["#####", "#....", "#....", "#....", "#....", "#####"],
}
HEART6 = ["##.##", "#####", "#####", "#####", ".###.", "..#.."]
SIGN_X = 1130
SIGN_Y_TOP = -45
SIGN_PIECES = [("I", 685, WHITE), ("heart", 690, RED), ("O", 695, WHITE),
               ("U", 700, WHITE), ("C", 705, WHITE)]
SIGN_BOARD_Z = (684, 711)
SIGN_TEXT_POS = (1129, -46, 698)
SIGN_TEXT_LINES = ["中国海洋大学", "西海岸校区欢迎您", "", ""]
SIGN_TEXT_BLOCK = "minecraft:pale_oak_wall_sign[facing=west,waterlogged=false]"

LAMPS = [(1115, z) for z in (668, 682, 698, 714, 730)] + \
        [(1140, z) for z in (668, 678, 719, 730)]
# round 4: the four east-row lamps moved x1145 -> x1140 -- x1145 is
# inside the new green terraces flanking the staircase (they would
# be buried in the terrace solid); x1140 lines the terrace front.
TREES = [(1118, 666), (1118, 730), (1138, 666), (1138, 732),
         (1118, 682), (1118, 714), (1138, 676), (1138, 722),
         (1122, 664), (1134, 664), (1122, 732), (1134, 732),
         (1126, 668), (1126, 728), (1136, 668), (1136, 728)]
# round 8 (2026-12-01, found by the 1000-point check): the four
# east-row trees were at x1142 -- inside the round-4 green terraces
# (x1141-1151), so the terrace solid overwrote their planters and
# trunks and only floating leaves were left on the terrace grass.
# Moved 4 west to x1138, onto the plaza paving in front of the
# terraces (clear of the sign, lamps, lawns and rings), where
# photos 01/06 show the young trees standing in rows. The south
# one goes to z732 (not z730): at z730 its y-43 leaves would eat
# the (1140,730) lamp's blue banner at (1139,-43,730).
# round 3: two long rectangles ON the central axis (photo 06):
# west lawn x1116-1127, east lawn x1133-1140, both z695-701.
LAWNS = [(1116, 695, 1127, 701), (1133, 695, 1140, 701)]  # x0,z0,x1,z1
CANOPY_RODS = (691, 693, 697, 701, 704, 705)  # round 3: 6 pairs

# --- green terraces flanking the west staircase (round 4) ---
# (x0, x1, z0, z1, top_y): three tiers per side, grass tops at
# y-44 / y-40 / y-36, quartz solid below. The north tier 3 starts
# at z666 (not z664): the north wing's base runs to z665, and its
# top slab (y-36) already covers z664-665 there.
TERRACES = [
    (1141, 1144, 664, 679, -44), (1145, 1148, 664, 679, -40),
    (1149, 1151, 666, 679, -36),
    (1141, 1144, 717, 732, -44), (1145, 1148, 717, 732, -40),
    (1149, 1151, 717, 732, -36),
]

# --- round 6: ground OUTSIDE the building (2026-12-01) ---------------
# The building itself is done (r5: 14/14 visual diffs cleared). The
# renders still show two ground problems outside it:
#  G1. East of the complex = Hao Hai Square (OSM place=square): a big
#      smooth-sandstone slab x1259-1340, z640-760, y-49/-50, which
#      reads as a yellow sand field. The real square (photos
#      haohaiguangchang 01/02, aerial 08) is a central lawn with
#      light paved paths around it, trees along the lawn edges, the
#      red sign + 3 flagpoles at its east edge, and the N-S road
#      further east (x1416-1422, already in v11, untouched). The
#      sign/flagpoles are vertical features, NOT done in this round
#      (ground only). The dark stone-brick lot east of the square
#      (x1341+, another plot) is untouched.
#  G2. South of the west plaza (x1100-1147, z741-800): mottled
#      white/gray/light-gray concrete + a grey band x1117-1124.
#      Photo 06: south of the plaza is road + lawn. Repaved as clean
#      light-gray paving (plaza extension, z741-772) + a lawn
#      (z773-800), matching the plaza itself. The grey band is NOT a
#      confirmed real road in any photo (v11 only) -- it is paved
#      over, not kept.
# Both areas are levelled flat (east to y-49, south to y-47 = the
# west plaza level); columns below the level are filled with dirt so
# nothing floats. Columns whose top is above the level or is not a
# ground block (stairs, structures, leaves) are skipped, never
# cleared -- the v11 east stub stairs (stone, x1259-1268, z685-708)
# stay exactly as they are.
GROUND_EAST = (1259, 1340, 640, 760)   # x0, x1, z0, z1, Hao Hai Square
GROUND_EAST_LEVEL = -49
GROUND_EAST_LAWN = (1266, 1333, 647, 753)  # x0, x1, z0, z1
GROUND_SOUTH = (1100, 1147, 741, 800)  # x0, x1, z0, z1
GROUND_SOUTH_LEVEL = -47
GROUND_SOUTH_PAVE_Z = 772  # z741-772 paving, z773-800 lawn
GROUND_TREES_EAST = ([(1270, z) for z in
                      (652, 668, 684, 700, 716, 732)] +
                     # (1270,748) sits inside the south wing base
                     # (x<=1270, z737-780): its trunk would clash with
                     # the base wall. Shifted 2 east, same z.
                     [(1272, 748)] +
                     [(1331, z) for z in
                      (652, 668, 684, 700, 716, 732, 748)])
# v11 east stub stairs -- a real structure, never levelled or cleared.
# Columns inside this bbox are skipped even when their top is a flat
# ground block 1-2 above the level (the stairs' side walls).
GROUND_PROTECT_STAIRS = (1259, 1268, 685, 708)  # x0, x1, z0, z1
# Round 6b: two v11 remnants the 1-2-above rule cannot reach, both
# flat-topped old ground sitting in the middle of the new lawn, both
# absent from photos 06/08 -- levelled explicitly, not by a global
# threshold (a global 4-high threshold would also catch the
# grey/light-grey concrete at the building's southeast edge, whose
# purpose is not established). (x0, x1, z0, z1, max blocks above
# the level that may be cleared here.)
#  - sandstone platform: solid stone bricks + sandstone cap, 4 high,
#    x1263-1269, z728-740, at the lawn's southwest corner.
#  - red pillar: lone 5-high red-concrete pillar in the lawn centre,
#    (1305,700), red y-47..-43 on grass y-48.
GROUND_FORCE_LEVEL = (
    (1263, 1269, 728, 740, 4),
    (1305, 1305, 700, 700, 6),
)
GROUND_TREES_SOUTH = ([(1104, z) for z in (778, 788, 798)] +
                      [(1143, z) for z in (778, 788, 798)])
# ground tops we are allowed to replace (paving / soil / grass).
# Includes the flat old-ground features found in the round-6
# diagnostics: red concrete stripe (east lawn), cyan terracotta /
# concrete powder (south strip). Structural blocks (smooth stone,
# quartz slab, calcite -- the H structure's tops) are deliberately
# NOT here, so a structure top can never be levelled by mistake.
GROUND_OK_TOPS = {
    "minecraft:smooth_sandstone", "minecraft:sandstone",
    "minecraft:grass_block", "minecraft:dirt",
    "minecraft:stone", "minecraft:smooth_stone",
    "minecraft:white_concrete", "minecraft:gray_concrete",
    "minecraft:light_gray_concrete", "minecraft:red_concrete",
    "minecraft:cyan_terracotta", "minecraft:gray_concrete_powder",
    "minecraft:light_gray_concrete_powder",
    "minecraft:white_concrete_powder", "minecraft:stone_bricks",
    "minecraft:cracked_stone_bricks", "minecraft:cobblestone",
    "minecraft:gravel", "minecraft:grass_path",
    "minecraft:coarse_dirt", "minecraft:podzol",
    "minecraft:rooted_dirt", "minecraft:moss_block",
}


def _ground_tree(d, stats, tx, tz, ground_y):
    """Plaza-style young tree on a ground top at ground_y (same shape
    as the west plaza trees: dirt planter, 4-high trunk, leaves)."""
    def put(x, y, z, b, key):
        d[(x, y, z)] = b
        stats[key] = stats.get(key, 0) + 1
    put(tx, ground_y, tz, DIRT, "tree_planter")
    for y in range(ground_y + 1, ground_y + 5):
        put(tx, y, tz, LOG, "tree_trunk")
    for (dx, dz) in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        put(tx + dx, ground_y + 3, tz + dz, LEAF, "tree_leaves")
    for (dx, dz) in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]:
        put(tx + dx, ground_y + 4, tz + dz, LEAF, "tree_leaves")
    put(tx, ground_y + 5, tz, LEAF, "tree_leaves")


def ground_design(tops):
    """Round 6 ground fixes. tops: {(x, z): (y, block)} top-solid
    from the v11 world AFTER the junk drop (see build_full_v12), so a
    column whose top was a junk block (trapdoor, daylight detector,
    barrel...) is judged by the real ground block underneath it.
    Returns (design, deletions, stats). design: {(x, y, z): block};
    deletions: cells above the new level that are cleared -- only flat
    ground blocks 1-2 above the level, outside the protected stairs
    bbox (the red concrete stripe in the east lawn, the raised
    stone-bricks strip south of the plaza, one stray gray block).
    Anything higher than 2 above the level, or inside the stairs
    bbox, is a stair or a structure and is skipped, never cleared.
    Stair/structure columns are skipped, never touched."""

    def _in_protect(x, z):
        px0, px1, pz0, pz1 = GROUND_PROTECT_STAIRS
        return px0 <= x <= px1 and pz0 <= z <= pz1

    def _force_level_max(x, z):
        """Max blocks above the level that may be cleared for this
        column under GROUND_FORCE_LEVEL, or 0 if it is not a
        force-level column."""
        for (fx0, fx1, fz0, fz1, m) in GROUND_FORCE_LEVEL:
            if fx0 <= x <= fx1 and fz0 <= z <= fz1:
                return m
        return 0

    d = {}
    dels = set()
    stats = {}
    skipped = []

    def put(x, y, z, b, key):
        d[(x, y, z)] = b
        stats[key] = stats.get(key, 0) + 1

    def level_column(x, z, new_block, level, key):
        """Replace the column's ground top with new_block at `level`.
        Fill below with dirt if the old top is lower. If the old top
        is a flat ground block 1-2 above the level and the column is
        outside the protected stairs bbox, clear the blocks above the
        level and level it (a flat old-ground feature, not a
        structure). If the old top is higher than 2 above the level,
        inside the stairs bbox, or is not a ground block, the column
        is skipped outright -- it is a stair or a structure, and
        clearing it from here could gut something that must stay
        (e.g. the v11 east stub stairs and their sandstone side
        walls, the H structure at the square's north edge)."""
        t = tops.get((x, z))
        if not t:
            stats["skipped_no_top"] = stats.get("skipped_no_top", 0) + 1
            skipped.append((x, z))
            return False
        old_y, old_b = t
        if old_b not in GROUND_OK_TOPS:
            stats["skipped_not_ground_or_above"] = \
                stats.get("skipped_not_ground_or_above", 0) + 1
            skipped.append((x, z))
            return False
        if old_y > level:
            fl = _force_level_max(x, z)
            limit = fl if fl else 2
            if old_y - level <= limit and not _in_protect(x, z):
                for y in range(level + 1, old_y + 1):
                    dels.add((x, y, z))
                stats["levelled_flat"] = stats.get("levelled_flat", 0) + 1
                if fl:
                    stats["levelled_force"] = \
                        stats.get("levelled_force", 0) + 1
                put(x, level, z, new_block, key)
                return True
            stats["skipped_not_ground_or_above"] = \
                stats.get("skipped_not_ground_or_above", 0) + 1
            skipped.append((x, z))
            return False
        if old_y < level:
            for y in range(old_y + 1, level):
                put(x, y, z, DIRT, "ground_fill_dirt")
        put(x, level, z, new_block, key)
        return True

    # ---- G1. east square (Hao Hai Square) ----
    ex0, ex1, ez0, ez1 = GROUND_EAST
    lx0, lx1, lz0, lz1 = GROUND_EAST_LAWN
    for x in range(ex0, ex1 + 1):
        for z in range(ez0, ez1 + 1):
            in_lawn = lx0 <= x <= lx1 and lz0 <= z <= lz1
            level_column(x, z, GRASS if in_lawn else LGREY,
                         GROUND_EAST_LEVEL,
                         "east_lawn" if in_lawn else "east_paving")
    for (tx, tz) in GROUND_TREES_EAST:
        _ground_tree(d, stats, tx, tz, GROUND_EAST_LEVEL)
    # ---- G2. south strip ----
    sx0, sx1, sz0, sz1 = GROUND_SOUTH
    for x in range(sx0, sx1 + 1):
        for z in range(sz0, sz1 + 1):
            in_lawn = z > GROUND_SOUTH_PAVE_Z
            level_column(x, z, GRASS if in_lawn else LGREY,
                         GROUND_SOUTH_LEVEL,
                         "south_lawn" if in_lawn else "south_paving")
    for (tx, tz) in GROUND_TREES_SOUTH:
        _ground_tree(d, stats, tx, tz, GROUND_SOUTH_LEVEL)
    if skipped:
        xs = [s[0] for s in skipped]
        zs = [s[1] for s in skipped]
        stats["skipped_bbox"] = {"count": len(skipped),
                                 "x": [min(xs), max(xs)],
                                 "z": [min(zs), max(zs)]}
        stats["skipped_sample"] = [[x, z] for x, z in skipped[:12]]
    return d, dels, stats


# --- atrium (round 7, 2026-12-01) --------------------------------------
# Probe findings (v11 world, staging-v11, read-only, 2026-12-01):
# - 8 floor slabs (y-47,-41,-36,-33,-29,-25,-21,-17) with a central
#   void through all of them. The void is 51x29 (x1175-1225, z684-712)
#   at the lower floors and flares to 61x39 (x1170-1230, z679-717)
#   above y-36. A full-height Arnis glass ring wall encloses the
#   void at every inter-floor gap; the y-18 slab (andesite, 51x29)
#   caps the void just under the top floor; the skylight
#   (x1178-1222, z686-710, glass y-14) sits above the void.
# - The real atrium (photos 03/04, same hall): an open void with
#   glass balustrades (NOT full-height glass walls), the wooden
#   "Chuangxiang zhi Zhou" boat hanging in the middle, two dark steel
#   bridges across the void, a wide wooden staircase on the north
#   side, a glass-grid roof under the skylight, a ground-floor hall
#   (service desk, bookshelves, plants), and a full-height glass
#   wall at the east end with reading rooms behind it.
# What this round does (interior only; the exterior is untouched):
#  1. delete the Arnis glass ring walls (keep the east one, rebuilt
#     as the east glass wall) and the y-18 cap slab, so the void is
#     open from the ground floor to the skylight;
#  2. glass balustrades (clear glass) at every gallery edge;
#  3. the boat (parametric hull: pointed leaf plan, keel rising to
#     bow/stern, alternating birch / shroomlight layers, oak keel,
#     upturned tips, 4 chains up to the roof, 4 guy wires down to
#     the ground floor);
#  4. two dark steel bridges (deck y-21, glass balustrades) across
#     the void at x1178-1181 and x1219-1222;
#  5. the north wooden staircase (solid quartz wedge, birch side
#     wall, oak cap rail) rising eastward to the first gallery;
#  6. the ceiling grid (white concrete, every 3) at y-15 under the
#     skylight (the skylight itself -- glass y-14, frame y-12, curb
#     y-11 -- is NOT touched);
#  7. the ground floor: atrium floor in smooth quartz (flush with
#     the ground floor), service desk, bookshelf rows, plants;
#  8. the east glass wall (clear glass + gray transoms/mullions) at
#     the void's east edge, with simple bookshelf hints behind it
#     and on the north/south galleries.
# What is NOT done (no photo basis): the reading rooms behind the
# galleries (only glass + bookshelf hints), the top-floor gallery
# edge at y-16 (roof structure + skylight well, left as v11).

BIRCH = "minecraft:birch_planks"
SHROOM = "minecraft:shroomlight"
CHAIN = "minecraft:chain"
BOOK = "minecraft:bookshelf"
DEEP = "minecraft:polished_deepslate"

ATRIUM_FLOORS = (-47, -41, -36, -33, -29, -25, -21, -17)
VOID_LOWER = (1175, 1225, 684, 712)   # x0, x1, z0, z1
VOID_UPPER = (1170, 1230, 679, 717)


def _rect_perimeter(x0, x1, z0, z1):
    cells = set()
    for z in range(z0, z1 + 1):
        cells.add((x0, z))
        cells.add((x1, z))
    for x in range(x0, x1 + 1):
        cells.add((x, z0))
        cells.add((x, z1))
    return cells


# void-edge perimeters (the slab-edge columns the ring walls sit on)
ATRIUM_PER_LOWER = _rect_perimeter(1174, 1226, 683, 713)  # 164 cells
ATRIUM_PER_UPPER = _rect_perimeter(1169, 1231, 678, 718)  # 204 cells
# east edges (kept, rebuilt as the east glass wall -- never deleted)
ATRIUM_EAST_LOWER = {(1226, z) for z in range(683, 714)}
ATRIUM_EAST_UPPER = {(1231, z) for z in range(678, 719)}
# gallery balustrades: (slab_y, perimeter) -- balustrade at slab_y+1.
# The top slab (-17) has no balustrade: its edge (y-16) is roof
# structure + the skylight well, left as v11.
ATRIUM_BALUSTRADES = [
    (-41, ATRIUM_PER_LOWER), (-36, ATRIUM_PER_LOWER),
    (-33, ATRIUM_PER_UPPER), (-29, ATRIUM_PER_UPPER),
    (-25, ATRIUM_PER_UPPER), (-21, ATRIUM_PER_UPPER),
]
# staircase opening in the y-40 balustrade (north edge, z683):
# the flight arrives there, so no glass across its x-range.
ATRIUM_STAIR_GAP_X = (1176, 1183)

# boat (parametric hull, centre x1200, z698)
BOAT_CX, BOAT_CZ = 1200, 698
BOAT_X = (1184, 1216)
BOAT_KEEL = -27          # keel at midship; rises 5 toward the ends
BOAT_DECK = -19
BOAT_LIGHT_LAYERS = (-26, -24, -22)   # shroomlight light strips
# chains: 4, from the deck edge up to the ceiling grid (y-18..-15)
BOAT_CHAINS = [(1191, 694), (1191, 702), (1209, 694), (1209, 702)]
# guy wires: 4 diagonals from the hull down to the ground floor.
# (x, z_start, z_end): north wires run to z683, south to z713.
BOAT_WIRES = [(1192, 692, 683), (1208, 692, 683),
              (1192, 704, 713), (1208, 704, 713)]

# bridges across the void (deck y-21, flush with the y-21 gallery)
ATRIUM_BRIDGES = ((1178, 1181), (1219, 1222))  # west, east x-ranges
ATRIUM_BRIDGE_Y = -21
ATRIUM_BRIDGE_Z = (678, 718)

# north wooden staircase: flight x1176-1183 rising eastward from the
# ground floor (y-47) to the first gallery (y-40); steps z676-682,
# birch side wall at z683 (the void edge); landing x1184-1190 at y-40.
ATRIUM_STAIR_X = (1176, 1183)
ATRIUM_STAIR_Z = (676, 682)
ATRIUM_STAIR_WALL_Z = 683
ATRIUM_STAIR_TOP = -40
ATRIUM_LANDING = (1184, 1190, 676, 682)  # x0, x1, z0, z1, at y-40

# ceiling grid under the skylight (y-15; the skylight glass y-14,
# frame y-12 and curb y-11 are NOT touched)
ATRIUM_GRID_Y = -15
ATRIUM_GRID_X = (1178, 1222)
ATRIUM_GRID_Z = (686, 710)

# ground floor: atrium floor (smooth quartz, flush with the ground
# floor slab), service desk, bookshelf rows, planters
ATRIUM_FLOOR_Y = -47
ATRIUM_DESK = (1217, 1221, 696, 700)  # x0, x1, z0, z1, at y-46
ATRIUM_PLANTERS = [(1180, 690), (1180, 706), (1220, 690), (1220, 706)]
# bookshelf rows: north (against the north wall), south (against the
# south wall), east (behind the east glass wall). Ground floor: 2
# high (y-46/-45); gallery hints at y-32 / y-24: 1 high.
ATRIUM_BOOK_N = (1185, 1215, 662, 663)   # x0, x1, z0, z1
ATRIUM_BOOK_S = (1185, 1215, 733, 734)
ATRIUM_BOOK_E = (1250, 1251, 685, 710)


def _boat_hull():
    """Parametric hull: (x, y, z) -> block. Leaf plan (pointed ends),
    keel rising toward bow/stern, alternating birch / shroomlight
    layers, oak keel spine, upturned tips 1 above the deck."""
    cells = {}
    for x in range(BOAT_X[0], BOAT_X[1] + 1):
        t = (x - BOAT_X[0]) / (BOAT_X[1] - BOAT_X[0])
        s = math.sin(math.pi * t)
        half_w = max(1, round(6 * s ** 0.7))
        keel = BOAT_KEEL + round(5 * (1 - s))
        for y in range(keel, BOAT_DECK + 1):
            for z in range(BOAT_CZ - half_w, BOAT_CZ + half_w + 1):
                if y == keel and z == BOAT_CZ:
                    b = LOG
                elif y in BOAT_LIGHT_LAYERS:
                    b = SHROOM
                else:
                    b = BIRCH
                cells[(x, y, z)] = b
    # upturned bow/stern tips, 1 above the deck
    for x in (BOAT_X[0], BOAT_X[1]):
        for z in range(BOAT_CZ - 1, BOAT_CZ + 2):
            cells[(x, BOAT_DECK + 1, z)] = BIRCH
    return cells


def atrium_design():
    """Interior atrium design. Returns (design, stats)."""
    d = {}
    stats = {}

    def put(x, y, z, b, key):
        d[(x, y, z)] = b
        stats[key] = stats.get(key, 0) + 1

    # ---------- A1. balustrades (clear glass at every gallery edge) --
    for (slab_y, per) in ATRIUM_BALUSTRADES:
        y = slab_y + 1
        for (x, z) in per:
            if (x, z) in ATRIUM_EAST_LOWER or (x, z) in ATRIUM_EAST_UPPER:
                continue  # east edge: the east glass wall covers it
            if y == -40 and z == 683 and \
                    ATRIUM_STAIR_GAP_X[0] <= x <= ATRIUM_STAIR_GAP_X[1]:
                continue  # staircase opening
            put(x, y, z, GLASS, "atrium_balustrade")

    # ---------- A2. east glass wall ----------------------------------
    # lower: x1226, y-47..-35, z684-712; upper: x1231, y-34..-14,
    # z679-717. Gray transoms at each floor level, gray mullions
    # every 4 in z.
    for y in range(-47, -34):
        for z in range(VOID_LOWER[2], VOID_LOWER[3] + 1):
            put(1226, y, z, GLASS, "atrium_east_glass")
    for y in range(-34, -13):
        for z in range(VOID_UPPER[2], VOID_UPPER[3] + 1):
            put(1231, y, z, GLASS, "atrium_east_glass")
    for y in (-41, -36):
        for z in range(VOID_LOWER[2], VOID_LOWER[3] + 1):
            put(1226, y, z, GREY, "atrium_east_transom")
    for y in (-33, -29, -25, -21, -17):
        for z in range(VOID_UPPER[2], VOID_UPPER[3] + 1):
            put(1231, y, z, GREY, "atrium_east_transom")
    for z in range(VOID_LOWER[2], VOID_LOWER[3] + 1, 4):
        for y in range(-47, -34):
            put(1226, y, z, GREY, "atrium_east_mullion")
    for z in range(VOID_UPPER[2], VOID_UPPER[3] + 1, 4):
        for y in range(-34, -13):
            put(1231, y, z, GREY, "atrium_east_mullion")

    # ---------- A3. boat ----------------------------------------------
    for (x, y, z), b in _boat_hull().items():
        put(x, y, z, b, "atrium_boat")
    for (cx, cz) in BOAT_CHAINS:
        for y in range(BOAT_DECK + 1, ATRIUM_GRID_Y + 1):
            put(cx, y, cz, CHAIN, "atrium_boat_chain")
    for (wx, z0, z1) in BOAT_WIRES:
        for y in range(-25, -46, -1):
            z = z0 + round(((-25 - y) * (z1 - z0)) / 21)
            put(wx, y, z, IRON, "atrium_boat_wire")

    # ---------- A4. bridges -------------------------------------------
    for (bx0, bx1) in ATRIUM_BRIDGES:
        for x in range(bx0, bx1 + 1):
            for z in range(ATRIUM_BRIDGE_Z[0], ATRIUM_BRIDGE_Z[1] + 1):
                put(x, ATRIUM_BRIDGE_Y, z, DEEP, "atrium_bridge_deck")
                put(x, ATRIUM_BRIDGE_Y - 1, z, BLACK,
                    "atrium_bridge_beam")
        for ex in (bx0 - 1, bx1 + 1):
            for z in range(ATRIUM_BRIDGE_Z[0], ATRIUM_BRIDGE_Z[1] + 1):
                put(ex, ATRIUM_BRIDGE_Y + 1, z, GLASS,
                    "atrium_bridge_balustrade")

    # ---------- A5. north wooden staircase ----------------------------
    for x in range(ATRIUM_STAIR_X[0], ATRIUM_STAIR_X[1] + 1):
        top = -47 + (x - ATRIUM_STAIR_X[0])
        for z in range(ATRIUM_STAIR_Z[0], ATRIUM_STAIR_Z[1] + 1):
            for y in range(-47, top + 1):
                put(x, y, z, Q, "atrium_stair")
        for y in range(-47, top + 1):
            put(x, y, ATRIUM_STAIR_WALL_Z, BIRCH, "atrium_stair_wall")
        put(x, top + 1, ATRIUM_STAIR_WALL_Z, LOG, "atrium_stair_rail")
    lx0, lx1, lz0, lz1 = ATRIUM_LANDING
    for x in range(lx0, lx1 + 1):
        for z in range(lz0, lz1 + 1):
            put(x, ATRIUM_STAIR_TOP, z, Q, "atrium_landing")

    # ---------- A6. ceiling grid --------------------------------------
    for x in range(ATRIUM_GRID_X[0], ATRIUM_GRID_X[1] + 1, 3):
        for z in range(ATRIUM_GRID_Z[0], ATRIUM_GRID_Z[1] + 1):
            put(x, ATRIUM_GRID_Y, z, WHITE, "atrium_grid")
    for z in range(ATRIUM_GRID_Z[0], ATRIUM_GRID_Z[1] + 1, 3):
        for x in range(ATRIUM_GRID_X[0], ATRIUM_GRID_X[1] + 1):
            put(x, ATRIUM_GRID_Y, z, WHITE, "atrium_grid")

    # ---------- A7. ground floor --------------------------------------
    for x in range(VOID_LOWER[0], VOID_LOWER[1] + 1):
        for z in range(VOID_LOWER[2], VOID_LOWER[3] + 1):
            put(x, ATRIUM_FLOOR_Y, z, Q, "atrium_floor")
    dx0, dx1, dz0, dz1 = ATRIUM_DESK
    for x in range(dx0, dx1 + 1):
        for z in range(dz0, dz1 + 1):
            put(x, ATRIUM_FLOOR_Y + 1, z, Q, "atrium_desk")
    for x in range(dx0, dx1 + 1):
        put(x, ATRIUM_FLOOR_Y + 1, dz0 - 1, BIRCH, "atrium_desk_front")
    for (px, pz) in ATRIUM_PLANTERS:
        put(px, ATRIUM_FLOOR_Y + 1, pz, DIRT, "atrium_planter")
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                put(px + dx, ATRIUM_FLOOR_Y + 2, pz + dz, LEAF,
                    "atrium_planter")
        put(px, ATRIUM_FLOOR_Y + 3, pz, LEAF, "atrium_planter")

    # ---------- A8. bookshelf rows / gallery hints --------------------
    for (bx0, bx1, bz0, bz1) in (ATRIUM_BOOK_N, ATRIUM_BOOK_S,
                                 ATRIUM_BOOK_E):
        for x in range(bx0, bx1 + 1):
            for z in range(bz0, bz1 + 1):
                put(x, ATRIUM_FLOOR_Y + 1, z, BOOK, "atrium_bookshelf")
                put(x, ATRIUM_FLOOR_Y + 2, z, BOOK, "atrium_bookshelf")
    for y in (-32, -24):
        for (bx0, bx1, bz0, bz1) in (ATRIUM_BOOK_N, ATRIUM_BOOK_S,
                                     ATRIUM_BOOK_E):
            for x in range(bx0, bx1 + 1):
                for z in range(bz0, bz1 + 1):
                    put(x, y, z, BOOK, "atrium_gallery_bookshelf")

    return d, stats


def atrium_deletions():
    """Cells that must be AIR in the final state (the Arnis glass ring
    walls around the void + the y-18 cap slab). Never includes a cell
    the atrium design writes (balustrades, east wall, boat tips,
    chains, staircase side wall, bridge beams) -- the build skips
    design cells and the all_deletions_air check would fail on them.
    The design set is subtracted at the end so any future design cell
    that touches the ring is excluded automatically."""
    design, _stats = atrium_design()
    out = set()
    lower = ATRIUM_PER_LOWER - ATRIUM_EAST_LOWER
    upper = ATRIUM_PER_UPPER - ATRIUM_EAST_UPPER
    # lower ring: the gaps below the y-36 slab (y-46..-37), except
    # the y-41 slab level and the y-40 balustrade level.
    for y in range(-46, -36):
        if y in (-41, -40):
            continue
        for (x, z) in lower:
            out.add((x, y, z))
    # upper ring: y-35..-19, except the slab levels (-33,-29,-25,-21)
    # and the balustrade levels (-32,-28,-24,-20). y-35/-34 (the flare
    # step) IS deleted: the upper ring there is a wall, not a
    # balustrade.
    for y in range(-35, -18):
        if y in (-33, -29, -25, -21, -32, -28, -24, -20):
            continue
        for (x, z) in upper:
            out.add((x, y, z))
    # the y-18 cap slab over the void, except the design cells at
    # y-18: the boat's upturned tips and the chains.
    keep = set()
    for x in (BOAT_X[0], BOAT_X[1]):
        for z in range(BOAT_CZ - 1, BOAT_CZ + 2):
            keep.add((x, BOAT_DECK + 1, z))
    for (cx, cz) in BOAT_CHAINS:
        keep.add((cx, BOAT_DECK + 1, cz))
    for x in range(VOID_LOWER[0], VOID_LOWER[1] + 1):
        for z in range(VOID_LOWER[2], VOID_LOWER[3] + 1):
            if (x, -18, z) not in keep:
                out.add((x, -18, z))
    out -= set(design)
    return out


def _build_bar(d, stats, name, x0, x1, z0, z1, roof_y):
    """Finned bar above the low base: walls y-35..roof_y-1, flat roof
    at roof_y, 1-row parapet at roof_y+1. Sparse slit windows in the
    middle band of the walls."""
    def put(x, y, z, b, key):
        d[(x, y, z)] = b
        stats[key] = stats.get(key, 0) + 1

    slit_y0, slit_y1 = roof_y - 9, roof_y - 4
    for z in range(z0, z1 + 1):
        for y in range(-35, roof_y):
            for x in (x0, x1):
                if (z0 < z < z1 and z % 6 == 3
                        and slit_y0 <= y <= slit_y1):
                    put(x, y, z, LGLASS, f"{name}_slit")
                else:
                    put(x, y, z, Q if z % 2 == 0 else LGREY,
                        f"{name}_fin")
    for x in range(x0, x1 + 1):
        for y in range(-35, roof_y):
            for z in (z0, z1):
                if (x0 < x < x1 and x % 6 == 3
                        and slit_y0 <= y <= slit_y1):
                    put(x, y, z, LGLASS, f"{name}_slit")
                else:
                    put(x, y, z, Q if x % 2 == 0 else LGREY,
                        f"{name}_fin")
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            put(x, roof_y, z, LGREY, f"{name}_roof")
    for x in range(x0, x1 + 1):
        put(x, roof_y + 1, z0, LGREY, f"{name}_parapet")
        put(x, roof_y + 1, z1, LGREY, f"{name}_parapet")
    for z in range(z0, z1 + 1):
        put(x0, roof_y + 1, z, LGREY, f"{name}_parapet")
        put(x1, roof_y + 1, z, LGREY, f"{name}_parapet")


def _build_base(d, stats, name, x0, x1, z0, z1, court):
    """Low podium base under a wing: finned outer faces y-47..-36
    with sparse slits, flat light-gray roof at y-36 (the courtyard
    stays open to the sky)."""
    def put(x, y, z, b, key):
        # The north base wraps the tower's corners: never overwrite
        # the tower/podium's own cells (x1152-1253, z660-665) -- its
        # west/east faces, shadow bands and ledge are the tower's.
        if 1152 <= x <= 1253 and 660 <= z <= 665:
            return
        d[(x, y, z)] = b
        stats[key] = stats.get(key, 0) + 1

    for z in range(z0, z1 + 1):
        for y in range(-47, -35):
            for x in (x0, x1):
                if (z0 < z < z1 and z % 6 == 3
                        and -44 <= y <= -39):
                    put(x, y, z, LGLASS, f"{name}_slit")
                else:
                    put(x, y, z, Q if z % 2 == 0 else LGREY,
                        f"{name}_fin")
    for x in range(x0, x1 + 1):
        for y in range(-47, -35):
            for z in (z0, z1):
                if (x0 < x < x1 and x % 6 == 3
                        and -44 <= y <= -39):
                    put(x, y, z, LGLASS, f"{name}_slit")
                else:
                    put(x, y, z, Q if x % 2 == 0 else LGREY,
                        f"{name}_fin")
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if court and court[0] <= x <= court[1] \
                    and court[2] <= z <= court[3]:
                continue
            put(x, -36, z, LGREY, f"{name}_roof")


def wing_deletions():
    """Cells the wing rebuild must clear to air: the bars' old west
    strips (setback), everything above each bar's roof/parapet, and
    everything above the base top (y-35..-8) over the rest of each
    base footprint -- the v11 wing interior has stray walls/bumps
    above the base top (e.g. the -34 bump at x1162-1168, z650).
    The tower's own cells (x1152-1253, z660-665) are never cleared,
    and neither are the open courtyards (already open ground)."""
    out = set()
    bar_cells = {}
    for (_name, x0, x1, z0, z1, roof_y, old_west) in WING_BARS:
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                bar_cells[(x, z)] = roof_y
        if old_west is not None:
            for x in range(old_west, x0):
                for y in range(-35, -7):
                    for z in range(z0, z1 + 1):
                        out.add((x, y, z))
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                perim = (x in (x0, x1) or z in (z0, z1))
                top = roof_y + 1 if perim else roof_y
                for y in range(top + 1, -7):
                    out.add((x, y, z))
    for (_name, x0, x1, z0, z1, court) in WING_BASES:
        cx0, cx1, cz0, cz1 = court
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if cx0 <= x <= cx1 and cz0 <= z <= cz1:
                    continue  # courtyard: open ground
                if (x, z) in bar_cells:
                    continue  # handled by the above-roof clear
                if 1152 <= x <= 1253 and 660 <= z <= 665:
                    continue  # the tower's own cells
                for y in range(-35, -7):
                    out.add((x, y, z))
    return out


def complex_design():
    """Full v12 round-3 redesign of the learning complex.
    Returns (design, stats). design: {(x,y,z): block-state-string} --
    non-air blocks only. Air cells that must be cleared from v11 are
    listed separately by deletions()."""
    d = {}
    stats = {}

    def put(x, y, z, b, key=None):
        d[(x, y, z)] = b
        if key:
            stats[key] = stats.get(key, 0) + 1

    z0, z1 = LEARN_Z

    # ---------- 1. podium face x1152 (unchanged from round 1) ----------
    for z in range(z0, z1 + 1):
        bay = PODIUM_BAY[0] <= z <= PODIUM_BAY[1]
        for y in range(PODIUM_Y[0], PODIUM_Y[1] + 1):
            if y == -36:
                put(PODIUM_X, y, z, Q, "podium_cap")
            elif y in (-39, -38) and 664 <= z <= 682:
                put(PODIUM_X, y, z, RED, "podium_banner")
            elif bay:
                if y in (-48, -47):
                    put(PODIUM_X, y, z, GREY, "podium_entry_shadow")
                elif y in (-44, -42):
                    put(PODIUM_X, y, z, GREY, "podium_bay_transom")
                elif z in (691, 694, 697, 700, 703, 706) \
                        and -46 <= y <= -40:
                    put(PODIUM_X, y, z, GREY, "podium_bay_mullion")
                elif -46 <= y <= -40:
                    put(PODIUM_X, y, z, BLUE, "podium_bay_glass")
                else:
                    put(PODIUM_X, y, z, Q, "podium_quartz")
            elif z % 3 == 0 and -46 <= y <= -40:
                put(PODIUM_X, y, z, BLUE, "podium_slit")
            else:
                put(PODIUM_X, y, z, Q, "podium_quartz")
    for z in range(686, 711):
        put(PODIUM_X, -35, z, Q, "podium_top_parapet")

    # ---------- 2. tower face x1157: fins, dark strips, 37 opening ------
    # Round 3: the finned face runs y-32..-13 only. Below it
    # (y-35..-33) the face is OPEN (deletions) and the glass-hall
    # band behind it (section 2b, x1158) shows. The dark side strips
    # stay full height but are now near-black (photo 02).
    for z in range(z0, z1 + 1):
        opening = PORTAL_A[0] <= z <= PORTAL_A[1]
        band = (STRIP_L[0] <= z <= STRIP_L[1]) or (STRIP_R[0] <= z <= STRIP_R[1])
        for y in range(TOWER_Y[0], TOWER_Y[1] + 1):
            if opening:
                if y in (-16, -15):
                    put(TOWER_X, y, z, Q, "portal_lintel_a")
                elif y == -12:
                    put(TOWER_X, y, z, QB, "tower_cap")
                elif y >= -14:
                    # fins resume above the lintel (y-14/-13)
                    put(TOWER_X, y, z, Q if z % 2 == 0 else LGREY,
                        "tower_fin_over_lintel")
                # y-35..-17 inside the opening: air (deletions)
            elif band:
                if y == -12:
                    put(TOWER_X, y, z, QB, "tower_cap")
                else:
                    put(TOWER_X, y, z, BLACK, "portal_shadow_band")
            else:  # wings
                if y == -12:
                    put(TOWER_X, y, z, QB, "tower_cap")
                elif z % 2 == 0:
                    put(TOWER_X, y, z, Q, "tower_fin_light")
                else:
                    put(TOWER_X, y, z, LGREY, "tower_fin_dark")
    for z in range(z0, z1 + 1):
        put(TOWER_X, -11, z, WHITE, "tower_parapet")
    put(1160, -11, 715, QB, "tower_parapet")
    # round 3: the dark strips run the full height, including the
    # band rows (y-35..-33) where the fins are open.
    for z in list(range(STRIP_L[0], STRIP_L[1] + 1)) + \
            list(range(STRIP_R[0], STRIP_R[1] + 1)):
        for y in (-35, -34, -33):
            put(TOWER_X, y, z, BLACK, "portal_shadow_band")

    # ---------- 2b. glass-hall band (round 3, item B3) -------------------
    # Recessed 1 block (x1158), y-35..-33, full tower width: the
    # ground-floor glass curtain under the tower overhang, with one
    # horizontal transom (y-34). The B jambs (section 3) overwrite
    # the band at z680-682/714-716 -- the frames run down through it.
    for z in range(z0, z1 + 1):
        for y in (-35, -33):
            put(1158, y, z, BGLASS, "glass_hall_band")
        put(1158, -34, z, GREY, "glass_hall_transom")

    # ---------- 3. portal inner frames + glass (x1158-1160) ------------
    # step B: opening 31 (z683-713), jambs 3 wide, lintel 2 rows
    for z in list(range(680, 683)) + list(range(714, 717)):
        for y in range(-35, -17):
            put(1158, y, z, Q, "portal_jamb_b")
    for z in range(PORTAL_B[0], PORTAL_B[1] + 1):
        for y in (-18, -17):
            put(1158, y, z, Q, "portal_lintel_b")
    for z in range(PORTAL_B[0], PORTAL_B[1] + 1):
        for y in range(-16, -11):
            put(1158, y, z, Q, "portal_fill_b")
    # step C: opening 25 (z686-710), jambs 3 wide, lintel 1 row
    for z in list(range(683, 686)) + list(range(711, 714)):
        for y in range(-35, -18):
            put(1159, y, z, Q, "portal_jamb_c")
    for z in range(PORTAL_C[0], PORTAL_C[1] + 1):
        put(1159, -19, z, Q, "portal_lintel_c")
    for z in range(PORTAL_C[0], PORTAL_C[1] + 1):
        for y in range(-18, -11):
            put(1159, y, z, Q, "portal_fill_c")
    # step D: opening 19 (z689-707), jambs 3 wide, lintel 1 row, glass 15
    for z in list(range(686, 689)) + list(range(708, 711)):
        for y in range(-35, -19):
            put(1160, y, z, Q, "portal_jamb_d")
    for z in range(PORTAL_D[0], PORTAL_D[1] + 1):
        put(1160, -20, z, Q, "portal_lintel_d")
    for z in range(PORTAL_D[0], PORTAL_D[1] + 1):
        for y in range(-19, -11):
            put(1160, y, z, Q, "portal_fill_d")
    # round 3, item D6: mullions light-gray (was gray) so the slot
    # reads pale blue-gray; same rhythm (verticals every 2,
    # horizontals every 2).
    for z in range(GLASS_Z[0], GLASS_Z[1] + 1):
        for y in range(-35, -20):
            if z in (692, 694, 696, 698, 700, 702, 704):
                put(1160, y, z, LGREY, "portal_glass_mullion_v")
            elif y in (-33, -31, -29, -27, -25, -23):
                put(1160, y, z, LGREY, "portal_glass_mullion_h")
            else:
                put(1160, y, z, BLUE, "portal_glass")

    # ---------- 4. terrace + glass canopy over the entrance ------------
    # Terrace widened to the 37 opening (z680-716).
    for x in range(1153, 1157):
        for z in range(680, 717):
            put(x, -36, z, Q, "terrace_quartz")
    for x in range(1150, 1158):
        for z in range(690, 707):
            put(x, -33, z, GLASS, "canopy_glass")
    # round 3, item D8: 6 tie-rod pairs (was 2) so the rods read.
    for sz in CANOPY_RODS:
        put(1151, -32, sz, IRON, "canopy_tie_rod")
        put(1152, -31, sz, IRON, "canopy_tie_rod")
        put(1153, -30, sz, IRON, "canopy_tie_rod")

    # ---------- 5. south / north tower faces: fins, NO glass band ------
    # Round 3, item A1: the deep-blue band is deleted; fins run
    # through y-16/-15 to the cap (the aerial "band" was only the
    # roof-edge shadow line).
    for (fz, key) in ((736, "south"), (660, "north")):
        for x in range(1158, 1253):
            for y in range(-35, -11):
                if y == -12:
                    put(x, y, fz, QB, f"{key}_cap")
                elif x % 2 == 0:
                    put(x, y, fz, Q, f"{key}_fin_light")
                else:
                    put(x, y, fz, LGREY, f"{key}_fin_dark")

    # ---------- 5b. podium south/north faces + y-36 shadow band -------
    for (fz, key) in ((736, "podium_south"), (660, "podium_north")):
        for x in range(1152, 1254):
            for y in range(-46, -36):
                put(x, y, fz, Q if x % 2 == 0 else LGREY,
                    f"{key}_fin")
    for z in range(z0, z1 + 1):
        for y in range(-46, -36):
            put(1253, y, z, Q if z % 2 == 0 else LGREY, "podium_east_fin")
    for (fz, key) in ((736, "podium_south"), (660, "podium_north")):
        for x in range(1152, 1254):
            put(x, -36, fz, GREY, f"{key}_shadow_band")
    for z in range(z0, z1 + 1):
        put(TOWER_X, -36, z, GREY, "west_shadow_band")
        put(1253, -36, z, GREY, "east_shadow_band")

    # ---------- 5c. east annex (round 3, item B4) -----------------------
    # The v11 annex (x1254-1258) was a patchwork (light-blue glass,
    # gray squares, black bars, brown doors, floating lights). Now
    # solid quartz with a finned east face at x1258 and a clean
    # terrace cap at y-36.
    for x in range(1254, 1258):
        for z in range(z0, z1 + 1):
            for y in range(-48, -36):
                put(x, y, z, Q, "east_annex_fill")
    for z in range(z0, z1 + 1):
        for y in range(-46, -36):
            put(1258, y, z, Q if z % 2 == 0 else LGREY,
                "east_annex_fin")
        put(1258, -48, z, Q, "east_annex_base")
        put(1258, -47, z, Q, "east_annex_base")
    for x in range(1254, 1259):
        for z in range(z0, z1 + 1):
            put(x, -36, z, Q, "east_annex_terrace")

    # ---------- 6. east face x1253: fins + central slot -----------------
    # Round 3, item F13: slot mullions light-gray (was gray), same
    # rhythm as the west slot, so the east slot reads pale too.
    for z in range(z0, z1 + 1):
        for y in range(-35, -13):
            if 692 <= z <= 704:
                if y == -14:
                    put(1253, y, z, Q, "east_slot_lintel")
                elif z in (693, 695, 697, 699, 701, 703):
                    put(1253, y, z, LGREY, "east_slot_mullion_v")
                elif y in (-33, -31, -29, -27, -25, -23, -21, -19, -17,
                            -15):
                    put(1253, y, z, LGREY, "east_slot_mullion_h")
                else:
                    put(1253, y, z, BLUE, "east_slot_glass")
            elif z % 2 == 0:
                put(1253, y, z, Q, "east_fin_light")
            else:
                put(1253, y, z, LGREY, "east_fin_dark")

    # ---------- 7. roof: skylight (round 3, item C5; round 4: frame
    # lightened) ------------------------------------------------------
    # Glass shrunk to x1178-1222 z686-710 at y-14 (probe: the old
    # glass sits at y-14), light-gray stained glass; wide frame at
    # y-12 filling the old opening's ring; curb at y-11 around the
    # new opening. The old quartz curb ring is deleted (deletions()).
    # Round 4: the frame and curb are LIGHT gray, not mid gray --
    # in photo 06 the roof feature is a subtle pale rectangle, and
    # the mid-gray frame read as a dark border dominating the roof.
    # The mullions stay mid gray so the grid still reads.
    for x in range(1178, 1223):
        for z in range(686, 711):
            if x in (1190, 1200, 1210) or z == 698:
                put(x, -14, z, GREY, "skylight_mullion")
            else:
                put(x, -14, z, LGLASS, "skylight_glass")
    for x in list(range(1174, 1178)) + list(range(1223, 1227)):
        for z in range(683, 714):
            put(x, -12, z, LGREY, "skylight_frame")
    for z in list(range(683, 686)) + list(range(711, 714)):
        for x in range(1178, 1223):
            put(x, -12, z, LGREY, "skylight_frame")
    for z in range(686, 711):
        put(1177, -11, z, LGREY, "skylight_curb")
        put(1223, -11, z, LGREY, "skylight_curb")
    for x in range(1178, 1223):
        put(x, -11, 685, LGREY, "skylight_curb")
        put(x, -11, 711, LGREY, "skylight_curb")
    put(1184, -11, 730, "minecraft:quartz_slab", "roof_clutter_fix")
    put(1215, -11, 675, "minecraft:quartz_slab", "roof_clutter_fix")
    for (bx, bz) in ((1170, 668), (1238, 724)):
        for dx in range(3):
            for dz in range(3):
                put(bx + dx, -9, bz + dz, WHITE, "roof_plant_box")
                put(bx + dx, -8, bz + dz, LGREY, "roof_plant_top")

    # ---------- 8. plaza (round 3, item E10/E11) ------------------------
    # Pave the whole plaza ground FIRST (uniform light gray) -- this
    # clears the v11 smooth-stone joint grid, stone-brick edging,
    # stone/dirt corner, road edge at z739-740, cyan bits. Then the
    # features overwrite it (rings, then lawns so the lawns sit on
    # top of the rings).
    for x in range(1110, 1151):
        for z in range(660, 741):
            put(x, -47, z, LGREY, "plaza_paving")
    for x in range(1110, 1151):
        for z in range(660, 741):
            r = math.hypot(x - 1130, z - 698)
            if any(abs(r - rr) < 0.6 for rr in (8, 14, 20)):
                put(x, -47, z, GREY, "plaza_ring")
    for (x0l, z0l, x1l, z1l) in LAWNS:
        for x in range(x0l, x1l + 1):
            for z in range(z0l, z1l + 1):
                put(x, -47, z, GRASS, "plaza_lawn")
    # 8d. sign: white board + blue ends, 6-row letters, hedge behind,
    #     + wall sign with the board's text (round 2, item 6a)
    for z in range(SIGN_BOARD_Z[0], SIGN_BOARD_Z[1] + 1):
        put(SIGN_X, -46, z, WHITE, "sign_board")
    put(SIGN_X, -46, SIGN_BOARD_Z[0], "minecraft:blue_concrete", "sign_board_end")
    put(SIGN_X, -46, SIGN_BOARD_Z[1], "minecraft:blue_concrete", "sign_board_end")
    for name, z0s, mat in SIGN_PIECES:
        glyph = HEART6 if name == "heart" else FONT6[name]
        for r in range(6):
            for c in range(5):
                if glyph[r][c] != "#":
                    continue
                put(SIGN_X, SIGN_Y_TOP + r, z0s + c, mat,
                    "sign_heart" if name == "heart" else "sign_letters")
    put(*SIGN_TEXT_POS, SIGN_TEXT_BLOCK, "sign_text_block")
    for z in range(686, 710):
        put(1131, -46, z, LEAF, "sign_hedge")
        put(1131, -45, z, LEAF, "sign_hedge")
    # 8e. (round 4: the podium-front hedge is REMOVED -- photo 06
    # shows stepped green terraces flanking the staircase here, not
    # a hedge row. The terraces are built in section 9b below.)
    # 8f. lamp posts (round 3, item E11): gray concrete posts (the
    # quartz pillars read as thin blue rods once the blue banner was
    # the only visible part) + gray disc heads, blue banners kept.
    for (lx, lz) in LAMPS:
        for y in range(-46, -38):
            put(lx, y, lz, GREY, "lamp_post")
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                put(lx + dx, -38, lz + dz,
                    "minecraft:smooth_stone_slab", "lamp_head")
        bx = lx + 1 if lx < 1130 else lx - 1
        for y in (-43, -42, -41):
            put(bx, y, lz, "minecraft:blue_concrete", "lamp_banner")
    # 8g. trees
    for (tx, tz) in TREES:
        put(tx, -47, tz, DIRT, "tree_planter")
        for y in range(-46, -42):
            put(tx, y, tz, LOG, "tree_trunk")
        for (dx, dz) in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            put(tx + dx, -44, tz + dz, LEAF, "tree_leaves")
        for (dx, dz) in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]:
            put(tx + dx, -43, tz + dz, LEAF, "tree_leaves")
        put(tx, -42, tz, LEAF, "tree_leaves")

    # ---------- 9. grand west staircase (now 37 wide, z680-716) ---------
    for x in range(1141, 1152):
        top = x - 1187  # x1141 -> -46 ... x1151 -> -36 (terrace level)
        for z in range(680, 717):
            for y in range(-47, top + 1):
                put(x, y, z, Q, "staircase")

    # ---------- 9b. green terraces flanking the staircase (round 4) ----
    # Photo 06: on both sides of the central staircase, stepped
    # green terraces (3 tiers) rise from the plaza to the podium.
    # Each tier is a solid quartz block with a grass top; the tiers
    # step east (toward the tower) as they rise, mirroring the
    # staircase's own rise (x1141 -> -46 ... x1151 -> -36).
    for (tx0, tx1, tz0, tz1, ttop) in TERRACES:
        for x in range(tx0, tx1 + 1):
            for z in range(tz0, tz1 + 1):
                for y in range(-47, ttop):
                    put(x, y, z, Q, "terrace_step")
                put(x, ttop, z, GRASS, "terrace_green")

    # ---------- 10. east staircase: REMOVED in round 3 (item F12) ------
    # No photo shows a grand flight on the east face; the small v11
    # stub stairs (stone, x1260-1268) stay as the v11 copy.

    # ---------- 11. wings (round 3, item A2) ----------------------------
    for (name, x0, x1, zw0, zw1, court) in WING_BASES:
        _build_base(d, stats, name, x0, x1, zw0, zw1, court)
    for (name, x0, x1, zw0, zw1, roof_y, _old_west) in WING_BARS:
        _build_bar(d, stats, name, x0, x1, zw0, zw1, roof_y)

    # ---------- 11b. courtyard floors (round 5) -------------------------
    # The wing courtyards are open pits (v11 atrium floors: a mix of
    # white concrete and stone bricks, uneven y-45..-48). The white
    # concrete reads as a bright white hole in the render -- the
    # photo shows the courtyards as gray paved recesses. Unify each
    # court floor to stone bricks, filled level to y-45 (the highest
    # existing floor point), so the pit reads as a gray recess.
    for (_name, _x0, _x1, _z0, _z1, court) in WING_BASES:
        cx0, cx1, cz0, cz1 = court
        for x in range(cx0, cx1 + 1):
            for z in range(cz0, cz1 + 1):
                for y in range(-48, -44):
                    put(x, y, z, "minecraft:stone_bricks",
                        "court_floor")

    # ---------- 11c. annex terrace cap (round 8) -----------------------
    # The north wing base roof (section 11) overwrites the annex
    # terrace cap's north corner (x1254-1258, z662-665, y-36) with
    # light gray. Re-apply the quartz cap so the annex terrace is
    # uniformly quartz (item B4); the 1000-point check caught the
    # 5x4 light-gray seam.
    for x in range(1254, 1259):
        for z in range(z0, z1 + 1):
            put(x, -36, z, Q, "east_annex_terrace")

    # ---------- 12. atrium interior (round 7) --------------------------
    # Interior only: the atrium sits inside the tower, under the
    # skylight. None of these cells touch the exterior (west facade,
    # wings, glass slot, skylight, plaza).
    ad, astats = atrium_design()
    d.update(ad)
    for k, v in astats.items():
        stats[k] = stats.get(k, 0) + v
    return d, stats


def deletions():
    """Cells that must be AIR in the final state but are solid in v11
    (or written by an older design round)."""
    out = set()
    # 1. widen the A opening 27 -> 37: v11 fin columns at x1157
    for z in list(range(680, 685)) + list(range(712, 717)):
        for y in range(-35, -16):
            out.add((1157, y, z))
    #    widen the B opening 23 -> 31: v11 wall at x1158. The band
    #    rows (y-35..-33) are design-solid there (the glass-hall band
    #    spans the full width behind the opening), so clear only
    #    y-32..-19; the B lintel (y-18/-17) is design-solid too.
    for z in list(range(683, 687)) + list(range(710, 714)):
        for y in range(-32, -18):
            out.add((1158, y, z))
    #    widen the C opening 19 -> 25: v11 wall at x1159
    for z in list(range(686, 689)) + list(range(708, 711)):
        for y in range(-35, -19):
            out.add((1159, y, z))
    #    widen the D opening 15 -> 19: v11 jambs at x1160
    for z in list(range(689, 691)) + list(range(706, 708)):
        for y in range(-35, -20):
            out.add((1160, y, z))
    # 3. interior floor slabs crossing the glass shaft (x1161/x1162,
    #    y-33/-29/-25/-21, glass width z691-705): andesite + glowstone
    for x in (1161, 1162):
        for y in (-33, -29, -25, -21):
            for z in range(691, 706):
                out.add((x, y, z))
    # Round 3, item B3: the tower face at x1157, y-35..-33 is OPEN
    # (the glass-hall band behind it shows) except the dark strips,
    # which the design writes as black concrete, and the canopy
    # glass row (y-33, z690-706), which is the canopy's edge flush
    # with the tower face.
    for y in (-35, -34, -33):
        for z in range(662, 735):
            if (STRIP_L[0] <= z <= STRIP_L[1]
                    or STRIP_R[0] <= z <= STRIP_R[1]):
                continue
            if y == -33 and 690 <= z <= 706:
                continue
            out.add((1157, y, z))
    # Round 3, item C5: the old skylight curb ring (quartz, y-11)
    # goes; the new gray curb sits around the smaller opening.
    for z in range(682, 715):
        out.add((1173, -11, z))
        out.add((1227, -11, z))
    for x in range(1174, 1227):
        out.add((x, -11, 682))
        out.add((x, -11, 714))
    # Round 3, item A2: wing setbacks + above-roof clears.
    out |= wing_deletions()
    # Round 7: atrium -- the Arnis glass ring walls around the void
    # and the y-18 cap slab over it.
    out |= atrium_deletions()
    return out


def sign_spec():
    """Wall-sign TileEntity spec for the board text (round 2, item 6a).
    Returns (pos, block_state_string, messages)."""
    return SIGN_TEXT_POS, SIGN_TEXT_BLOCK, SIGN_TEXT_LINES


if __name__ == "__main__":
    d, s = complex_design()
    print("blocks:", len(d))
    print("stats:", s)
    print("deletions:", len(deletions()))
    # bounds check against the full-volume box
    (x0, y0, z0), (sx, sy, sz) = BOX
    outside = [(k, v) for k, v in d.items()
               if not (x0 <= k[0] < x0 + sx and y0 <= k[1] < y0 + sy
                       and z0 <= k[2] < z0 + sz)]
    print("outside box:", len(outside), outside[:10])
    outside_del = [c for c in deletions()
                   if not (x0 <= c[0] < x0 + sx and y0 <= c[1] < y0 + sy
                           and z0 <= c[2] < z0 + sz)]
    print("deletions outside box:", len(outside_del), outside_del[:10])
    overlap = set(d) & deletions()
    print("design/deletion overlap:", len(overlap), list(overlap)[:10])
    print("box check done")

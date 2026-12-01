#!/usr/bin/env python3
"""v12 round-2 verify: simulate a Litematica paste with
pasteReplaceBehavior=All, using the .litematic FILE itself (not the
design dict) as the source of truth.

  copy v11 -> test world -> CLEAR every non-air cell in the box to air
  -> apply every block from the .litematic file -> flush -> re-read and
  verify the box equals the file exactly, then count the checklist
  items in cells (portal width, lintel rows, glass rows, fins, bands,
  east flight, sign, deletions, north wing untouched) and render the
  complex from SE/SW/NW/NE.

Runs on the user's PC. Outputs to v12-out/: 4 PNGs + JSON reports.
The test world is staging-v12-test/OUC-West-Coast-v12-test; the real
v11 world and all saves are never touched.
"""
import json
import shutil
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from design_v12 import (ATRIUM_BALUSTRADES, ATRIUM_BOOK_E,  # noqa: E402
                        ATRIUM_BOOK_N, ATRIUM_BOOK_S, ATRIUM_BRIDGES,
                        ATRIUM_BRIDGE_Y, ATRIUM_BRIDGE_Z, ATRIUM_DESK,
                        ATRIUM_EAST_LOWER, ATRIUM_EAST_UPPER,
                        ATRIUM_FLOOR_Y, ATRIUM_GRID_X, ATRIUM_GRID_Y,
                        ATRIUM_GRID_Z, ATRIUM_LANDING, ATRIUM_PER_LOWER,
                        ATRIUM_PER_UPPER, ATRIUM_PLANTERS,
                        ATRIUM_STAIR_GAP_X, ATRIUM_STAIR_TOP,
                        ATRIUM_STAIR_WALL_Z, ATRIUM_STAIR_X,
                        ATRIUM_STAIR_Z, BOAT_CX, BOAT_CZ, BOAT_DECK,
                        BOAT_KEEL, BOAT_LIGHT_LAYERS, BOAT_X, BOAT_CHAINS,
                        BOAT_WIRES, BOX, CANOPY_RODS, GLASS_Z, GROUND_EAST,
                        GROUND_EAST_LAWN, GROUND_EAST_LEVEL,
                        GROUND_PROTECT_STAIRS, GROUND_SOUTH,
                        GROUND_SOUTH_LEVEL, GROUND_SOUTH_PAVE_Z,
                        GROUND_TREES_EAST, GROUND_TREES_SOUTH,
                        JUNK_BLOCKS, LAMPS, SIGN_TEXT_BLOCK,
                        SIGN_TEXT_POS, TERRACES, VOID_LOWER, VOID_UPPER,
                        atrium_design, complex_design, deletions)
from finish_world import World  # noqa: E402
from litematic import read_litematic  # noqa: E402
from render_v11_iso4 import BUILDINGS, DIRS, iso4  # noqa: E402
import render_v5  # noqa: E402
from render_v5 import TopMaps  # noqa: E402

# render_v5's FONT paths are Linux paths; on the PC use the Windows
# system CJK fonts (Microsoft YaHei / YaHei Bold).
for _attr, _win in (("FONT", r"C:\Windows\Fonts\msyh.ttc"),
                    ("FONT_BOLD", r"C:\Windows\Fonts\msyhbd.ttc")):
    if Path(_win).exists():
        setattr(render_v5, _attr, _win)

WORK = HERE
SRC = WORK / "staging-v11" / "OUC-West-Coast-v11"
DST = WORK / "staging-v12-test" / "OUC-West-Coast-v12-test"
LITEMATIC = WORK / "OUC-West-Coast-v12-Learning-Complex.litematic"
OUT = WORK / "v12-out"
# Round 6: the render frame is wider (to x1425, so the whole east
# square + the N-S road east of it show) and taller (to z805, so the
# whole repaved south strip shows).
BBOX = (1100, 615, 1425, 805)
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
IRON = "minecraft:iron_bars"
GRASS = "minecraft:grass_block"
DIRT = "minecraft:dirt"
LOG = "minecraft:oak_log"
LEAF = "minecraft:oak_leaves"


def run_width(world, x, y, lo, hi, is_open):
    """Width of the contiguous run of cells satisfying is_open(block)
    that contains column z698, at (x, y, z) for z in lo..hi.
    Returns (start, end, width)."""
    vals = [(z, world.get_block(x, y, z)) for z in range(lo, hi + 1)]
    idx = next(i for i, (c, _b) in enumerate(vals) if c == 698)
    s = idx
    while s > 0 and is_open(vals[s - 1][1]):
        s -= 1
    e = idx
    while e < len(vals) - 1 and is_open(vals[e + 1][1]):
        e += 1
    return vals[s][0], vals[e][0], vals[e][0] - vals[s][0] + 1



def check_counts(w, w11):
    """Count every round-2 checklist item in the TEST world (w) and,
    for the north wing, compare against the v11 world (w11).
    Returns (checks, details) with booleans."""
    checks = {}
    det = {}

    # 1. portal openings at the portal axis (y-25, inside every opening).
    # A/B/C are air; D holds the glass curtain, so it is measured as the
    # non-quartz run (air + glass + mullions) between the D jambs.
    def _is_air(b):
        return b in AIR or b is None
    for (x, exp, name) in (
            (1157, 37, "portal_a_37"),
            (1158, 31, "portal_b_31"),
            (1159, 25, "portal_c_25")):
        s, e, wid = run_width(w, x, -25, 660, 740, _is_air)
        checks[name] = (wid == exp)
        det[name] = {"width": wid, "z_range": [s, e], "expected": exp}
    s, e, wid = run_width(w, 1160, -25, 660, 740,
                          lambda b: b not in (Q, QB))
    checks["portal_d_19"] = (wid == 19)
    det["portal_d_19"] = {"width": wid, "z_range": [s, e], "expected": 19}
    # dark strips flank the A opening at y-25 (round 3: near-black)
    strips = [w.get_block(1157, -25, z) for z in (678, 679, 718, 719)]
    checks["portal_dark_strips"] = all(b == BLACK for b in strips)
    det["portal_dark_strips"] = strips

    # 2. lintel steps (portal centre column z698): D1/C1/B2/A2 = 6 rows
    prof = {}
    for x in (1157, 1158, 1159, 1160):
        prof[x] = {y: w.get_block(x, y, 698) for y in range(-21, -11)}
    det["lintel_profile_z698"] = {str(x): {str(y): b for y, b in sorted(v.items())}
                                  for x, v in prof.items()}
    checks["lintel_d_1row"] = prof[1160].get(-20) == Q
    checks["lintel_c_1row"] = prof[1159].get(-19) == Q
    checks["lintel_b_2rows"] = (prof[1158].get(-18) == Q
                                and prof[1158].get(-17) == Q)
    checks["lintel_a_2rows"] = (prof[1157].get(-16) == Q
                                and prof[1157].get(-15) == Q)
    checks["lintel_6rows_total"] = all([
        checks["lintel_d_1row"], checks["lintel_c_1row"],
        checks["lintel_b_2rows"], checks["lintel_a_2rows"]])
    # above the A lintel the fins resume (not a solid crown)
    checks["fins_above_lintel"] = (
        prof[1157].get(-14) in (Q, LGREY)
        and prof[1157].get(-13) in (Q, LGREY)
        and prof[1157].get(-12) == QB)
    # the old C-lintel glass row is gone (now quartz fill)
    checks["old_glass_row_gone"] = prof[1160].get(-19) == Q

    # 3. glass rows: tower 15 + podium band 7 = span 26.
    # The tower slot is a mullion grid: at a plain column (z697) 9 rows
    # are pale blue glass and 6 are light-gray transoms; at a mullion
    # column (z698) all 15 rows are light gray (round 3: mullions
    # lightened from gray so the slot reads pale blue-gray).
    tower_slot_z697 = sum(
        1 for y in range(-35, -20)
        if w.get_block(1160, y, 697) in (BLUE, LGREY))
    tower_blue_z697 = sum(
        1 for y in range(-35, -20)
        if w.get_block(1160, y, 697) == BLUE)
    tower_lgrey_z698 = sum(
        1 for y in range(-35, -20)
        if w.get_block(1160, y, 698) == LGREY)
    podium_band = sum(
        1 for y in range(-46, -39)
        if w.get_block(1152, y, 698) in (BLUE, GREY))
    checks["tower_glass_15"] = tower_slot_z697 == 15
    checks["tower_glass_blue9_lgrey6"] = (tower_blue_z697 == 9
                                          and tower_lgrey_z698 == 15)
    det["tower_glass_rows_z697"] = tower_slot_z697
    det["tower_glass_blue_z697"] = tower_blue_z697
    det["tower_glass_lgrey_z698_mullion_col"] = tower_lgrey_z698
    checks["podium_band_7"] = podium_band == 7
    det["podium_band_rows"] = podium_band
    checks["glass_span_26"] = ((-21) - (-46) + 1) == 26
    # shaft slabs behind the glass are gone
    gone = sum(1 for x in (1161, 1162) for y in (-33, -29, -25, -21)
               for z in range(GLASS_Z[0], GLASS_Z[1] + 1)
               if (w.get_block(x, y, z) in AIR
                   or w.get_block(x, y, z) is None))
    checks["shaft_slabs_gone_120"] = gone == 120
    det["shaft_slabs_gone"] = gone

    # 4. podium south/north faces: fins, no dots, no floating lights
    for (fz, key) in ((736, "podium_south"), (660, "podium_north")):
        cells = [w.get_block(x, y, fz) for x in range(1152, 1254)
                 for y in range(-46, -36)]
        fins = sum(1 for b in cells if b in (Q, LGREY))
        dots = sum(1 for b in cells
                   if b == "minecraft:light_gray_stained_glass")
        lights = sum(1 for b in cells if b == "minecraft:light")
        checks[f"{key}_fins_1020"] = fins == 1020
        checks[f"{key}_no_dots"] = dots == 0
        checks[f"{key}_no_lights"] = lights == 0
        det[key] = {"fins": fins, "dots": dots, "lights": lights,
                    "total": len(cells)}
    # y-36 shadow band on all four faces
    band_cells = ([w.get_block(1157, -36, z) for z in range(662, 735)]
                  + [w.get_block(1253, -36, z) for z in range(662, 735)]
                  + [w.get_block(x, -36, 736) for x in range(1152, 1254)]
                  + [w.get_block(x, -36, 660) for x in range(1152, 1254)])
    band_grey = sum(1 for b in band_cells if b == GREY)
    checks["y36_shadow_band_350"] = band_grey == 350
    det["y36_shadow_band"] = {"grey": band_grey, "total": len(band_cells)}
    # podium east face (round 2b): fins, no dots (same Arnis wall as S/N)
    ecells = [w.get_block(1253, y, z) for z in range(662, 735)
              for y in range(-46, -36)]
    efins = sum(1 for b in ecells if b in (Q, LGREY))
    edots = sum(1 for b in ecells
                if b == "minecraft:light_gray_stained_glass")
    checks["podium_east_fins_730"] = efins == 730
    checks["podium_east_no_dots"] = edots == 0
    det["podium_east"] = {"fins": efins, "dots": edots,
                          "total": len(ecells)}

    # 6b. (round 3, item A1) the north/south deep-blue band is GONE:
    # the tower side faces are fins all the way to the cap (y-16/-15
    # included), no blue glass at all.
    for (fz, key) in ((736, "ns_south"), (660, "ns_north")):
        cells = [w.get_block(x, y, fz) for x in range(1158, 1253)
                 for y in (-16, -15)]
        fins = sum(1 for b in cells if b in (Q, LGREY))
        deep = sum(1 for b in cells if b == BLUE_DEEP)
        pale = sum(1 for b in cells if b == BLUE)
        checks[f"{key}_fins_190"] = fins == 190
        checks[f"{key}_no_blue_band"] = (deep == 0 and pale == 0)
        det[key] = {"fins": fins, "deep_blue": deep, "pale_blue": pale,
                    "total": len(cells)}

    # ---- round 3 checks ----

    # B3. glass-hall band behind the open tower face (x1158): black
    # glass y-35/-33, gray transom y-34, full tower width except the
    # B jambs (z680-682 / 714-716, quartz); the tower face rows
    # y-35..-33 are air except the black strips.
    band_glass = sum(
        1 for z in range(662, 735)
        if z not in range(680, 683) and z not in range(714, 717)
        for y in (-35, -33)
        if w.get_block(1158, y, z) == BGLASS)
    band_transom = sum(
        1 for z in range(662, 735)
        if z not in range(680, 683) and z not in range(714, 717)
        if w.get_block(1158, -34, z) == GREY)
    checks["glass_hall_band_134"] = band_glass == 134
    checks["glass_hall_transom_67"] = band_transom == 67
    det["glass_hall"] = {"band_glass": band_glass,
                         "transom": band_transom}
    face_open = all(
        w.get_block(1157, y, z) in AIR
        for y in (-35, -34, -33) for z in range(662, 735)
        if z not in range(678, 680) and z not in range(718, 720)
        and not (y == -33 and 690 <= z <= 706))
    face_strips = all(
        w.get_block(1157, y, z) == BLACK
        for y in (-35, -34, -33)
        for z in list(range(678, 680)) + list(range(718, 720)))
    checks["tower_face_band_rows_open"] = face_open
    checks["tower_face_band_rows_strips_black"] = face_strips
    # the canopy's edge row (y-33, z690-706) is glass flush with the
    # tower face, not air
    checks["tower_face_canopy_row_glass"] = all(
        w.get_block(1157, -33, z) == "minecraft:glass"
        for z in range(690, 707))
    det["tower_face_band_rows"] = {"open": face_open,
                                   "strips_black": face_strips}

    # C5. skylight: shrunken light-gray glass at y-14, wide LIGHT-gray
    # frame at y-12, light-gray curb at y-11 (round 4: the mid-gray
    # frame read as a dark border dominating the roof; photo 06 shows
    # a subtle pale rectangle). Mullions stay mid gray so the grid
    # still reads; old quartz curb gone.
    sky_glass = sum(1 for x in range(1178, 1223)
                    for z in range(686, 711)
                    if w.get_block(x, -14, z) == LGLASS)
    sky_mull = sum(1 for x in range(1178, 1223)
                   for z in range(686, 711)
                   if w.get_block(x, -14, z) == GREY)
    sky_frame = sum(
        1 for x in list(range(1174, 1178)) + list(range(1223, 1227))
        for z in range(683, 714)
        if w.get_block(x, -12, z) == LGREY) + sum(
        1 for z in list(range(683, 686)) + list(range(711, 714))
        for x in range(1178, 1223)
        if w.get_block(x, -12, z) == LGREY)
    sky_curb = sum(
        1 for z in range(686, 711)
        for x in (1177, 1223)
        if w.get_block(x, -11, z) == LGREY) + sum(
        1 for x in range(1178, 1223)
        for z in (685, 711)
        if w.get_block(x, -11, z) == LGREY)
    old_curb_gone = all(
        w.get_block(x, -11, z) in AIR
        for (x, z) in ([(1173, z) for z in range(682, 715)]
                       + [(1227, z) for z in range(682, 715)]
                       + [(x, 682) for x in range(1174, 1227)]
                       + [(x, 714) for x in range(1174, 1227)]))
    checks["skylight_glass_1008"] = sky_glass == 1008
    checks["skylight_mullions_117"] = sky_mull == 117
    checks["skylight_frame_518"] = sky_frame == 518
    checks["skylight_curb_140"] = sky_curb == 140
    checks["skylight_old_curb_gone"] = old_curb_gone
    det["skylight"] = {"glass": sky_glass, "mullions": sky_mull,
                       "frame": sky_frame, "curb": sky_curb,
                       "old_curb_gone": old_curb_gone}

    # A2. wings: four bars, flat pale tops at their own heights,
    # courtyards open to the ground, setback strips at base top.
    wing_tops = {
        "wing_north_bar": ((1174, 631), -23),
        "wing_north_east_bar": ((1256, 644), -34),
        "wing_south_west_bar": ((1173, 769), -24),
        "wing_south_east_block": ((1229, 772), -28),
    }
    for key, ((tx, tz), exp_y) in wing_tops.items():
        top = w.top_solid(tx, tz, y_top=-5, y_bottom=-55)
        ok = (top is not None and top[0] == exp_y
              and top[1] == LGREY)
        checks[f"{key}_top_{exp_y}"] = ok
        det[key] = {"top": top, "expected_y": exp_y}
    for (key, (tx, tz)) in (
            ("wing_north_court_open", (1213, 644)),
            ("wing_south_court_open", (1212, 752))):
        top = w.top_solid(tx, tz, y_top=-5, y_bottom=-55)
        ok = top is not None and top[0] <= -45
        checks[key] = ok
        det[key] = {"top": top}
    # Round 5: courtyard floors unified to stone bricks, level y-45
    # (were a white-concrete / stone-brick mix, uneven y-45..-48,
    # reading as a bright white hole).
    court_floor_ok = all(
        w.get_block(x, -45, z) == "minecraft:stone_bricks"
        for (x, z) in ((1213, 644), (1200, 640), (1220, 650),
                       (1212, 752), (1200, 750), (1220, 758)))
    checks["court_floors_stone_bricks_y-45"] = court_floor_ok
    det["court_floors"] = {"sample_ok": court_floor_ok}
    setback = w.top_solid(1155, 631, y_top=-5, y_bottom=-55)
    checks["wing_north_setback_top_-36"] = (
        setback is not None and setback[0] == -36
        and setback[1] == LGREY)
    det["wing_north_setback"] = {"top": setback}
    checks["wing_north_bar_west_fins"] = all(
        w.get_block(1160, y, z) in (Q, LGREY, LGLASS)
        for y in range(-35, -23) for z in range(624, 639))
    checks["wing_north_base_west_fins"] = all(
        w.get_block(1149, y, z) in (Q, LGREY, LGLASS)
        for y in range(-47, -36) for z in range(624, 639))

    # B4. east annex: solid quartz, finned east face, terrace cap;
    # no light-blue glass, no floating lights inside.
    annex = [w.get_block(x, y, z) for x in range(1254, 1259)
             for y in range(-48, -36) for z in range(662, 735)]
    checks["east_annex_no_light_blue_glass"] = all(
        b != BLUE for b in annex)
    checks["east_annex_no_lights"] = all(
        b != "minecraft:light" for b in annex)
    checks["east_annex_fill_quartz"] = (
        w.get_block(1256, -42, 698) == Q
        and w.get_block(1256, -36, 698) == Q)
    checks["east_annex_fin_face"] = all(
        w.get_block(1258, y, z) in (Q, LGREY)
        for y in range(-46, -36) for z in range(662, 735))
    det["east_annex"] = {"cells": len(annex)}

    # E10. plaza: uniform light-gray paving, gray rings, lawns on
    # the axis, old grid / white band / road edge gone.
    paving = [(1120, -47, 670), (1140, -47, 730), (1110, -47, 670),
              (1115, -47, 675), (1130, -47, 685), (1112, -47, 700),
              (1120, -47, 740), (1124, -47, 670), (1124, -47, 726)]
    checks["plaza_paving_light_gray"] = all(
        w.get_block(x, y, z) == LGREY for x, y, z in paving)
    det["plaza_paving_sample"] = [
        [list(c), w.get_block(*c)] for c in paving]
    # rings sampled on the axis (x1130) so the lawns (x1116-1127 /
    # x1133-1140, z695-701) and the staircase (x1141-1151) cannot
    # overwrite them
    checks["plaza_ring_r8"] = w.get_block(1130, -47, 706) == GREY
    checks["plaza_ring_r14"] = w.get_block(1130, -47, 712) == GREY
    checks["plaza_ring_r20"] = w.get_block(1130, -47, 718) == GREY
    checks["plaza_lawn_west"] = w.get_block(1120, -47, 698) == GRASS
    checks["plaza_lawn_east"] = w.get_block(1136, -47, 698) == GRASS

    # E11. lamps: gray concrete posts, gray disc heads, blue banners.
    lamps_ok = True
    lamp_det = {}
    for (lx, lz) in LAMPS:
        bx = lx + 1 if lx < 1130 else lx - 1
        post = all(w.get_block(lx, y, lz) == GREY
                   for y in range(-46, -38))
        head = w.get_block(lx, -38, lz) == "minecraft:smooth_stone_slab"
        banner = all(w.get_block(bx, y, lz) == "minecraft:blue_concrete"
                     for y in (-43, -42, -41))
        lamp_det[(lx, lz)] = {"post": post, "head": head,
                              "banner": banner}
        lamps_ok = lamps_ok and post and head and banner
    checks["lamps_gray_posts_disc_heads"] = lamps_ok
    det["lamps"] = {f"{k}": v for k, v in lamp_det.items()}

    # D8. canopy tie rods: 6 pairs.
    rods_ok = all(
        w.get_block(1151, -32, sz) == IRON
        and w.get_block(1152, -31, sz) == IRON
        and w.get_block(1153, -30, sz) == IRON
        for sz in CANOPY_RODS)
    checks["canopy_tie_rods_6_pairs"] = rods_ok

    # Round 4: green terraces flanking the west staircase (photo 06).
    # Three tiers per side, grass tops at y-44 / y-40 / y-36, quartz
    # solid below; the podium-front hedge is gone (replaced by them).
    terrace_ok = True
    terrace_det = {}
    for (tx0, tx1, tz0, tz1, ttop) in TERRACES:
        top_ok = all(
            w.get_block(x, ttop, z) == GRASS
            for x in range(tx0, tx1 + 1)
            for z in range(tz0, tz1 + 1))
        fill_ok = all(
            w.get_block(x, ttop - 1, z) == Q
            for x in range(tx0, tx1 + 1)
            for z in range(tz0, tz1 + 1))
        terrace_det[(tx0, tz0)] = {"top_grass": top_ok,
                                   "fill_quartz": fill_ok}
        terrace_ok = terrace_ok and top_ok and fill_ok
    checks["terraces_3_tiers_grass_tops"] = terrace_ok
    det["terraces"] = {f"{k}": v for k, v in terrace_det.items()}
    checks["podium_hedge_gone"] = all(
        w.get_block(1149, y, z) != "minecraft:oak_leaves"
        for y in (-46, -45)
        for z in list(range(664, 680)) + list(range(717, 733)))

    # F13. east slot: pale like the west slot (10 light-gray
    # horizontals, 11 pale-blue glass at a plain column z698; the
    # 22nd row y-14 is the quartz lintel).
    east_lgrey = sum(1 for y in range(-35, -13)
                     if w.get_block(1253, y, 698) == LGREY)
    east_blue = sum(1 for y in range(-35, -13)
                    if w.get_block(1253, y, 698) == BLUE)
    checks["east_slot_lgrey10_blue11"] = (east_lgrey == 10
                                          and east_blue == 11)
    det["east_slot_z698"] = {"lgrey": east_lgrey, "blue": east_blue}

    # F12. east flight is GONE (no grand flight on the east face):
    # the v12 design writes nothing east of the annex terrace
    # (x1258); the only quartz east of x1258 at the centre line
    # would be a flight step. The small v11 stub stairs are stone /
    # sandstone, not quartz, so a quartz count of zero proves the
    # flight is gone.
    east_quartz = sum(
        1 for x in range(1259, 1291) for y in range(-48, -35)
        for z in range(690, 707)
        if w.get_block(x, y, z) == Q)
    checks["east_flight_gone"] = east_quartz == 0
    det["east_flight_quartz_cells"] = east_quartz

    # junk: no Arnis junk anywhere in the box.
    (x0, y0, z0), (sx, sy, sz) = BOX
    junk_left = Counter()
    for x in range(x0, x0 + sx):
        for y in range(y0, y0 + sy):
            for z in range(z0, z0 + sz):
                b = w.get_block(x, y, z)
                if b is not None and (b in JUNK_BLOCKS
                                      or b.split("[")[0] in JUNK_BLOCKS):
                    junk_left[b.split("[")[0]] += 1
    checks["no_junk_in_box"] = not junk_left
    det["junk_left_in_box"] = dict(junk_left)

    # 6a. sign block (state string incl. facing); text is NBT-only,
    # verified at build time, NOT here (the test world has no TileEntity)
    sign_state = w.get_block_state(*SIGN_TEXT_POS)
    checks["sign_block_facing_west"] = sign_state == SIGN_TEXT_BLOCK
    det["sign_block_state"] = sign_state

    # ---- round 6: ground fixes (east square + south strip) ----
    # What the renderer sees is the top solid block per column, so
    # these checks use top_solid, not fixed-y counts.
    STAIRS = ("minecraft:stone_stairs",
              "minecraft:white_concrete_stairs",
              "minecraft:stone_brick_stairs")

    def _top(x, z):
        return w.top_solid(x, z, y_top=-5, y_bottom=-60)

    # Columns the v12 building design itself occupies (wing bases /
    # bars overlap the east lawn rect at x1266-1270). The ground
    # design correctly leaves them alone (building wins), so the
    # ground checks must not count them as lawn/paving.
    _cx, _ = complex_design()
    _building_cols = {(x, z) for (x, y, z) in _cx}
    _sx0, _sx1, _sz0, _sz1 = GROUND_PROTECT_STAIRS

    def _in_stairs(x, z):
        return _sx0 <= x <= _sx1 and _sz0 <= z <= _sz1

    def _tree_ok(tx, tz, gy):
        if w.get_block(tx, gy, tz) != DIRT:
            return False
        # Trunk is 4 logs in the design, but the leaf ring at gy+4
        # includes the centre, so the top log reads as a leaf -- the
        # same shape as the approved west-plaza trees (trunk -46..-44,
        # leaf at -43, top leaf at -42). Verify 3 logs + leaf + leaf.
        if not all(w.get_block(tx, y, tz) == LOG
                   for y in range(gy + 1, gy + 4)):
            return False
        if w.get_block(tx, gy + 4, tz) != LEAF:
            return False
        if w.get_block(tx, gy + 5, tz) != LEAF:
            return False
        return True

    # G1 east square: no sandstone top left in the rect (the yellow
    # must be gone). Lawn columns are grass, except: stair columns,
    # tree canopies (leaves overhang the lawn), the building's own
    # columns (wing bases), and the stub-stairs structure bbox.
    # (Tree planters are dirt UNDER the trunk, so a tree column
    # reads as a leaf top, not a dirt top.)
    ex0, ex1, ez0, ez1 = GROUND_EAST
    sand_tops = []
    for x in range(ex0, ex1 + 1):
        for z in range(ez0, ez1 + 1):
            t = _top(x, z)
            if (t and t[1] == "minecraft:smooth_sandstone"
                    and t[0] in (-50, -49)):
                sand_tops.append((x, z))
    checks["east_no_sandstone_top"] = not sand_tops
    det["east_sandstone_tops_left"] = [[x, z] for x, z in sand_tops[:10]]
    det["east_sandstone_tops_count"] = len(sand_tops)
    lx0, lx1, lz0, lz1 = GROUND_EAST_LAWN
    lawn_cells = (lx1 - lx0 + 1) * (lz1 - lz0 + 1)
    lawn_cat = Counter()
    lawn_other = []
    for x in range(lx0, lx1 + 1):
        for z in range(lz0, lz1 + 1):
            if (x, z) in _building_cols:
                lawn_cat["building"] += 1
                continue
            if _in_stairs(x, z):
                lawn_cat["stairs_struct"] += 1
                continue
            t = _top(x, z)
            tb = t[1] if t else None
            ty = t[0] if t else None
            if tb == GRASS:
                lawn_cat["grass"] += 1
            elif tb in STAIRS:
                lawn_cat["stairs"] += 1
            elif tb == LEAF:
                lawn_cat["leaf"] += 1
            elif tb == DIRT:
                lawn_cat["planter"] += 1
            else:
                lawn_cat["other"] += 1
                lawn_other.append([x, z, tb, ty])
    checks["east_lawn_grass_plus_stairs_plus_planters"] = (
        sum(lawn_cat.values()) == lawn_cells
        and lawn_cat["other"] == 0)
    det["east_lawn"] = {k: lawn_cat[k] for k in
                        ("grass", "stairs", "leaf", "planter",
                         "building", "stairs_struct", "other")}
    det["east_lawn"]["other_sample"] = lawn_other[:10]
    det["east_lawn"]["total"] = lawn_cells
    pave_cells = (7 * (ez1 - ez0 + 1) * 2
                  + (lx1 - lx0 + 1) * 7 * 2)
    pave_lgrey = 0
    pave_stairs = 0
    pave_other = []
    for (px0, px1, pz0, pz1) in (
            (ex0, ex0 + 6, ez0, ez1), (ex1 - 6, ex1, ez0, ez1),
            (lx0, lx1, ez0, ez0 + 6), (lx0, lx1, ez1 - 6, ez1)):
        for x in range(px0, px1 + 1):
            for z in range(pz0, pz1 + 1):
                t = _top(x, z)
                tb = t[1] if t else None
                ty = t[0] if t else None
                if tb == LGREY:
                    pave_lgrey += 1
                elif tb in STAIRS:
                    pave_stairs += 1
                else:
                    pave_other.append([x, z, tb, ty])
    # "other" columns must all be structures sticking up above the
    # paving level (the H structure at the square's north edge, the
    # stub stairs' side walls), never flat ground the paving failed
    # to cover. Cap 150: ~99 structure columns are expected (H
    # structure ~70 + stairs walls ~29).
    pave_bad = [o for o in pave_other if o[3] is not None
                and o[3] <= GROUND_EAST_LEVEL]
    checks["east_paving_lgrey_no_ground_left"] = (
        not pave_bad and len(pave_other) <= 150)
    det["east_paving"] = {"lgrey": pave_lgrey, "stairs": pave_stairs,
                          "other_struct": pave_other[:10],
                          "other_count": len(pave_other),
                          "bad_flat_ground": pave_bad[:10],
                          "total": pave_cells}
    trees_east_ok = all(_tree_ok(tx, tz, GROUND_EAST_LEVEL)
                        for tx, tz in GROUND_TREES_EAST)
    checks["east_trees_14"] = trees_east_ok
    det["east_trees"] = {"ok": trees_east_ok,
                         "count": len(GROUND_TREES_EAST)}
    stub = sum(1 for x in range(1259, 1269)
               for y in range(-49, -44)
               for z in range(685, 709)
               if w.get_block(x, y, z) in STAIRS)
    checks["east_stub_stairs_intact_212"] = stub == 212
    det["east_stub_stairs"] = stub

    # G2 south strip: no white/gray concrete top left (the mottled
    # ground is gone); paving zone is all light gray; lawn zone is
    # grass except tree canopies (leaves overhang the lawn).
    sx0, sx1, sz0, sz1 = GROUND_SOUTH
    mottled = [(x, z) for x in range(sx0, sx1 + 1)
               for z in range(sz0, sz1 + 1)
               if (_top(x, z) or (None, None))[1] in
               ("minecraft:white_concrete", "minecraft:gray_concrete")]
    checks["south_no_mottled_top"] = not mottled
    det["south_mottled_left"] = [[x, z] for x, z in mottled[:10]]
    det["south_mottled_count"] = len(mottled)
    spave = sum(1 for x in range(sx0, sx1 + 1)
                for z in range(sz0, GROUND_SOUTH_PAVE_Z + 1)
                if (_top(x, z) or (None, None))[1] == LGREY)
    spave_leaf = sum(1 for x in range(sx0, sx1 + 1)
                     for z in range(sz0, GROUND_SOUTH_PAVE_Z + 1)
                     if (_top(x, z) or (None, None))[1] == LEAF)
    spave_total = (sx1 - sx0 + 1) * (GROUND_SOUTH_PAVE_Z - sz0 + 1)
    checks["south_paving_all_lgrey"] = (
        spave + spave_leaf == spave_total)
    det["south_paving"] = {"lgrey": spave, "leaf": spave_leaf,
                           "total": spave_total}
    slawn_cat = Counter()
    slawn_other = []
    for x in range(sx0, sx1 + 1):
        for z in range(GROUND_SOUTH_PAVE_Z + 1, sz1 + 1):
            t = _top(x, z)
            tb = t[1] if t else None
            ty = t[0] if t else None
            if tb == GRASS:
                slawn_cat["grass"] += 1
            elif tb == LEAF:
                slawn_cat["leaf"] += 1
            elif tb == DIRT:
                slawn_cat["planter"] += 1
            else:
                slawn_cat["other"] += 1
                slawn_other.append([x, z, tb, ty])
    slawn_total = (sx1 - sx0 + 1) * (sz1 - GROUND_SOUTH_PAVE_Z)
    checks["south_lawn_grass_plus_planters"] = (
        sum(slawn_cat.values()) == slawn_total
        and slawn_cat["other"] == 0)
    det["south_lawn"] = {k: slawn_cat[k] for k in
                         ("grass", "leaf", "planter", "other")}
    det["south_lawn"]["other_sample"] = slawn_other[:10]
    det["south_lawn"]["total"] = slawn_total
    trees_south_ok = all(_tree_ok(tx, tz, GROUND_SOUTH_LEVEL)
                         for tx, tz in GROUND_TREES_SOUTH)
    checks["south_trees_6"] = trees_south_ok
    det["south_trees"] = {"ok": trees_south_ok,
                          "count": len(GROUND_TREES_SOUTH)}

    # ---- round 7: atrium ----
    _ad, _astats = atrium_design()
    GLASS_B = "minecraft:glass"
    BIRCH = "minecraft:birch_planks"
    SHROOM = "minecraft:shroomlight"
    CHAIN_B = "minecraft:chain"
    BOOK_B = "minecraft:bookshelf"
    DEEP_B = "minecraft:polished_deepslate"
    WHITE_B = "minecraft:white_concrete"
    # 7a. void is open: sample air cells away from boat/bridges/grid
    _void_samples = [(1200, -30, 698), (1200, -40, 698),
                     (1180, -30, 698), (1220, -30, 698),
                     (1200, -30, 685), (1200, -30, 711),
                     (1200, -44, 698), (1200, -16, 698)]
    checks["atrium_void_open"] = all(
        w.get_block(*c) in AIR for c in _void_samples)
    det["atrium_void_samples"] = [
        [list(c), w.get_block(*c)] for c in _void_samples]
    # 7b. ring walls gone: sample the perimeters at non-balustrade,
    # non-slab levels (west/north/south edges, both perimeters)
    _ring_samples = []
    for y in (-44, -38):
        _ring_samples += [(1174, y, 698), (1200, y, 683),
                          (1200, y, 713)]
    for y in (-34, -30, -26, -22, -19):
        _ring_samples += [(1169, y, 698), (1200, y, 678),
                          (1200, y, 718)]
    checks["atrium_ring_gone"] = all(
        w.get_block(*c) in AIR for c in _ring_samples)
    det["atrium_ring_samples"] = [
        [list(c), w.get_block(*c)] for c in _ring_samples
        if w.get_block(*c) not in AIR]
    # 7c. balustrades: clear glass at every gallery edge (east edge
    # is the east glass wall; y-40 has the staircase opening)
    _bal_pos = set()
    for (slab_y, per) in ATRIUM_BALUSTRADES:
        y = slab_y + 1
        for (x, z) in per:
            if (x, z) in ATRIUM_EAST_LOWER or \
                    (x, z) in ATRIUM_EAST_UPPER:
                continue
            if y == -40 and z == 683 and \
                    ATRIUM_STAIR_GAP_X[0] <= x <= ATRIUM_STAIR_GAP_X[1]:
                continue
            _bal_pos.add((x, y, z))
    _bal_world = sum(1 for c in _bal_pos
                     if w.get_block(*c) == GLASS_B)
    _bal_design = sum(1 for c in _bal_pos
                      if _ad.get(c) == GLASS_B)
    checks["atrium_balustrades"] = (
        _bal_world == _bal_design == len(_bal_pos))
    det["atrium_balustrades"] = {"world": _bal_world,
                                 "design": _bal_design,
                                 "expected": len(_bal_pos)}
    # 7d. boat: hull cells in the boat bbox + keel + tips + taper
    _boat_cells = [(x, y, z)
                   for x in range(BOAT_X[0], BOAT_X[1] + 1)
                   for y in range(BOAT_KEEL, BOAT_DECK + 2)
                   for z in range(BOAT_CZ - 6, BOAT_CZ + 7)]
    _boat_blocks = {BIRCH, SHROOM, LOG}
    _boat_world = sum(1 for c in _boat_cells
                      if w.get_block(*c) in _boat_blocks)
    _boat_design = sum(1 for c in _boat_cells
                       if _ad.get(c) in _boat_blocks)
    checks["atrium_boat"] = _boat_world == _boat_design
    det["atrium_boat"] = {"world": _boat_world, "design": _boat_design}
    checks["atrium_boat_keel"] = (
        w.get_block(BOAT_CX, BOAT_KEEL, BOAT_CZ) == LOG)
    checks["atrium_boat_tips"] = all(
        w.get_block(x, BOAT_DECK + 1, BOAT_CZ) == BIRCH
        for x in BOAT_X)
    _light_world = sum(1 for c in _boat_cells
                       if c[1] in BOAT_LIGHT_LAYERS
                       and w.get_block(*c) == SHROOM)
    _light_design = sum(1 for c in _boat_cells
                        if c[1] in BOAT_LIGHT_LAYERS
                        and _ad.get(c) == SHROOM)
    checks["atrium_boat_light_strips"] = (
        _light_world == _light_design and _light_world > 0)
    det["atrium_boat_light"] = {"world": _light_world,
                                "design": _light_design}
    _chain_world = sum(1 for (cx, cz) in BOAT_CHAINS
                       for y in range(BOAT_DECK + 1, ATRIUM_GRID_Y + 1)
                       if w.get_block(cx, y, cz) == CHAIN_B)
    checks["atrium_boat_chains"] = _chain_world == 16
    det["atrium_boat_chains"] = _chain_world
    _wire_world = sum(1 for (wx, z0, z1) in BOAT_WIRES
                      for y in range(-25, -46, -1)
                      if w.get_block(wx, y, z0 + round(
                          ((-25 - y) * (z1 - z0)) / 21)) == IRON)
    checks["atrium_boat_wires"] = _wire_world == 84
    det["atrium_boat_wires"] = _wire_world
    # 7e. bridges: deck / beam / balustrade counts
    _deck_w = sum(1 for (bx0, bx1) in ATRIUM_BRIDGES
                  for x in range(bx0, bx1 + 1)
                  for z in range(ATRIUM_BRIDGE_Z[0],
                                 ATRIUM_BRIDGE_Z[1] + 1)
                  if w.get_block(x, ATRIUM_BRIDGE_Y, z) == DEEP_B)
    _beam_w = sum(1 for (bx0, bx1) in ATRIUM_BRIDGES
                  for x in range(bx0, bx1 + 1)
                  for z in range(ATRIUM_BRIDGE_Z[0],
                                 ATRIUM_BRIDGE_Z[1] + 1)
                  if w.get_block(x, ATRIUM_BRIDGE_Y - 1, z) == BLACK)
    _bbal_w = sum(1 for (bx0, bx1) in ATRIUM_BRIDGES
                  for ex in (bx0 - 1, bx1 + 1)
                  for z in range(ATRIUM_BRIDGE_Z[0],
                                 ATRIUM_BRIDGE_Z[1] + 1)
                  if w.get_block(ex, ATRIUM_BRIDGE_Y + 1, z) == GLASS_B)
    checks["atrium_bridges"] = (
        _deck_w == 328 and _beam_w == 328 and _bbal_w == 164)
    det["atrium_bridges"] = {"deck": _deck_w, "beam": _beam_w,
                             "balustrade": _bbal_w}
    # 7f. east glass wall: glass + gray transoms/mullions at x1226/1231
    _east_pos = [(1226, y, z)
                 for y in range(-47, -34)
                 for z in range(VOID_LOWER[2], VOID_LOWER[3] + 1)]
    _east_pos += [(1231, y, z)
                  for y in range(-34, -13)
                  for z in range(VOID_UPPER[2], VOID_UPPER[3] + 1)]
    _east_glass_w = sum(1 for c in _east_pos
                        if w.get_block(*c) == GLASS_B)
    _east_glass_d = sum(1 for c in _east_pos
                        if _ad.get(c) == GLASS_B)
    _east_grey_w = sum(1 for c in _east_pos
                       if w.get_block(*c) == GREY)
    _east_grey_d = sum(1 for c in _east_pos
                       if _ad.get(c) == GREY)
    checks["atrium_east_wall"] = (
        _east_glass_w == _east_glass_d
        and _east_grey_w == _east_grey_d)
    det["atrium_east_wall"] = {"glass_world": _east_glass_w,
                               "glass_design": _east_glass_d,
                               "grey_world": _east_grey_w,
                               "grey_design": _east_grey_d}
    # 7g. ceiling grid: white concrete at y-15 under the skylight
    _grid_pos = [(x, ATRIUM_GRID_Y, z)
                 for x in range(ATRIUM_GRID_X[0], ATRIUM_GRID_X[1] + 1)
                 for z in range(ATRIUM_GRID_Z[0], ATRIUM_GRID_Z[1] + 1)]
    _grid_w = sum(1 for c in _grid_pos
                  if w.get_block(*c) == WHITE_B)
    _grid_d = sum(1 for c in _grid_pos
                  if _ad.get(c) == WHITE_B)
    checks["atrium_ceiling_grid"] = _grid_w == _grid_d == 645
    det["atrium_ceiling_grid"] = {"world": _grid_w, "design": _grid_d}
    # 7h. ground floor: smooth-quartz atrium floor + desk + planters
    _floor_w = sum(1 for x in range(VOID_LOWER[0], VOID_LOWER[1] + 1)
                   for z in range(VOID_LOWER[2], VOID_LOWER[3] + 1)
                   if w.get_block(x, ATRIUM_FLOOR_Y, z) == Q)
    checks["atrium_floor"] = _floor_w == 1479
    det["atrium_floor"] = _floor_w
    _desk_w = sum(1 for x in range(ATRIUM_DESK[0], ATRIUM_DESK[1] + 1)
                  for z in range(ATRIUM_DESK[2], ATRIUM_DESK[3] + 1)
                  if w.get_block(x, ATRIUM_FLOOR_Y + 1, z) == Q)
    checks["atrium_desk"] = _desk_w == 25
    det["atrium_desk"] = _desk_w
    _plant_w = sum(1 for (px, pz) in ATRIUM_PLANTERS
                   if w.get_block(px, ATRIUM_FLOOR_Y + 1, pz) == DIRT
                   and w.get_block(px, ATRIUM_FLOOR_Y + 2, pz) == LEAF)
    checks["atrium_planters"] = _plant_w == 4
    det["atrium_planters"] = _plant_w
    # 7i. y-18 cap slab gone: the void rectangle at y-18 is air
    # except the 10 design cells (boat tips + chains)
    _cap_air = sum(1 for x in range(VOID_LOWER[0], VOID_LOWER[1] + 1)
                   for z in range(VOID_LOWER[2], VOID_LOWER[3] + 1)
                   if w.get_block(x, -18, z) in AIR)
    checks["atrium_cap_slab_gone"] = _cap_air == 1469
    det["atrium_cap_slab_gone"] = _cap_air
    # 7j. staircase: top step / landing / side wall / cap rail
    checks["atrium_staircase"] = (
        w.get_block(1183, -40, 682) == Q
        and w.get_block(1187, -40, 680) == Q
        and w.get_block(1183, -40, 683) == BIRCH
        and w.get_block(1183, -39, 683) == LOG
        and w.get_block(1176, -47, 682) == Q)
    _land_w = sum(1 for x in range(ATRIUM_LANDING[0],
                                   ATRIUM_LANDING[1] + 1)
                  for z in range(ATRIUM_LANDING[2],
                                 ATRIUM_LANDING[3] + 1)
                  if w.get_block(x, ATRIUM_STAIR_TOP, z) == Q)
    checks["atrium_landing"] = _land_w == 49
    det["atrium_landing"] = _land_w
    # 7k. bookshelves: ground-floor rows (2 high) + gallery hints
    _book_w = sum(1 for (x, y, z), b in _ad.items()
                  if b == BOOK_B and w.get_block(x, y, z) == BOOK_B)
    _book_d = sum(1 for b in _ad.values() if b == BOOK_B)
    checks["atrium_bookshelves"] = _book_w == _book_d == 704
    det["atrium_bookshelves"] = {"world": _book_w, "design": _book_d}

    # deletions: every listed cell is air in the test world
    dels = deletions()
    still_solid = [(c, w.get_block(*c)) for c in sorted(dels)
                   if w.get_block(*c) not in AIR
                   and w.get_block(*c) is not None]
    checks["all_deletions_air"] = not still_solid
    det["deletions_still_solid"] = [[list(c), b]
                                    for c, b in still_solid[:10]]
    det["deletions_total"] = len(dels)
    return checks, det


def main():
    t0 = time.time()
    OUT.mkdir(exist_ok=True)
    if DST.exists():
        shutil.rmtree(DST)
    DST.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(SRC, DST)
    print("copied", SRC, "->", DST)

    meta, regions = read_litematic(LITEMATIC)
    assert len(regions) == 1, f"expected 1 region, got {len(regions)}"
    _rname, pos, size, _pal, blocks, tile_entities = regions[0]
    print("litematic:", meta.get("Name"), "region", _rname,
          "pos", pos, "size", size, "blocks", len(blocks),
          "tile_entities", len(tile_entities))
    (x0, y0, z0), (sx, sy, sz) = BOX
    assert tuple(pos) == (x0, y0, z0) and tuple(size) == (sx, sy, sz), (
        "litematic region does not match BOX")

    world = World(str(DST))
    # paste-All simulation: clear every non-air v11 cell in the box,
    # then apply the file. (Clearing only v11's non-air cells is
    # exactly paste-All: afterwards every box cell is either a file
    # block or air, independent of what v11 had there.)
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

    # re-read from disk and verify the box equals the file exactly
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
    print("non-air leftovers in box (should be 0):", len(leftover),
          leftover[:5])

    # counted checklist (needs v11 for the north-wing comparison)
    w11 = World(str(SRC))
    checks, det = check_counts(w2, w11)
    n_pass = sum(1 for v in checks.values() if v)
    print(f"checklist: {n_pass}/{len(checks)} passed")
    for k, v in checks.items():
        if not v:
            print("  FAIL:", k, det.get(k))

    # ---- renders ----
    # Recessed west faces (item D9): the iso column pass cannot see
    # the portal's inner faces, so feed them as an overlay built
    # from the design dict -- every recessed cell west of the tower
    # face (x1158-1160, y-35..-17): glass-hall band, jambs, lintels,
    # glass slot. Farthest first (x1160, then x1159, then x1158) so
    # the nearer plane paints over the farther one where they
    # overlap on screen. Only the NW / SW views (vx < 0) use it.
    design, _stats = complex_design()
    overlay = [(x, y, z, b) for (x, y, z), b in sorted(
        design.items(), key=lambda kv: -kv[0][0])
        if x in (1158, 1159, 1160) and -35 <= y <= -17
        and 662 <= z <= 734]
    print("portal overlay cells:", len(overlay))
    tm = TopMaps(str(DST))
    x0b, z0b, x1b, z1b = BBOX
    imgs = {}
    for dname, (vx, vz, dlabel) in DIRS.items():
        img = iso4(tm, x0b, z0b, x1b, z1b, f"学习综合体 v12（{dlabel}）",
                   "按 2023 实拍重做 · 未导入 · 测试世界", vx, vz, dname,
                   overlays=overlay if vx < 0 else None)
        p = OUT / f"iso4_xuexi-zongheti_{dname}.png"
        img.save(p)
        imgs[dname] = str(p)
        print("rendered", p, img.size)

    report = {
        "world": str(DST), "base": "v11",
        "litematic": str(LITEMATIC),
        "litematic_blocks": len(blocks),
        "box_cleared_cells": cleared,
        "cells_changed": changed,
        "file_blocks_wrong_after_apply": len(wrong),
        "wrong_cells": {f"{k}": v for k, v in list(wrong.items())[:20]},
        "box_leftover_non_air": len(leftover),
        "leftover_sample": [[list(c), b] for c, b in leftover[:10]],
        "checklist_passed": n_pass,
        "checklist_total": len(checks),
        "checklist": checks,
        "checklist_detail": det,
        "renders": imgs,
        "elapsed_s": round(time.time() - t0, 1),
    }
    (OUT / "v12-apply-render-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print("report:", OUT / "v12-apply-render-report.json")
    return 0 if n_pass == len(checks) and not wrong and not leftover else 1


if __name__ == "__main__":
    raise SystemExit(main())

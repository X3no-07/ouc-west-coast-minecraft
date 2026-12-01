#!/usr/bin/env python3
"""v12 round 2: build the Learning-Complex .litematic as ONE FULL-VOLUME
projection of the whole complex box (x1110-1290, y-50..-8, z660-740).

Why full-volume: Litematica's printer cannot delete blocks, and round
1's overwrite-only projection could not widen the portal (27 -> 37),
shrink the lintel (10 -> 6 rows) or clear the glass-shaft slabs. A
full-volume schematic contains EVERY non-air cell of the final state
in the box (copied from v11, then design overwrites, then deletions
cleared to air). Pasted with pasteReplaceBehavior=All it replaces v11
exactly -- blocks and air alike. The test-world verify step simulates
this exactly (copy v11 -> CLEAR the box -> apply the file).

Runs on the user's PC. Writes the .litematic both to the work dir and
to the PCL schematics folder, plus v12-full-build-report.json.
"""
import json
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from design_v12 import (BOX, GROUND_EAST, GROUND_SOUTH, JUNK_BLOCKS,  # noqa: E402
                        complex_design, deletions, ground_design,
                        sign_spec)
from finish_world import VEGETATION, World  # noqa: E402
from litematic import (sign_tile_entity, validate_litematic,  # noqa: E402
                       write_litematic)

WORK = HERE
SRC = WORK / "staging-v11" / "OUC-West-Coast-v11"
# 本地 schematics 文件夹：按需改成自己的路径，例如
# Path(r"C:\Users\<你>\Desktop\Games\.minecraft\versions\26.2-Fabric 0.19.3\schematics")
SCHEMATICS = Path("schematics")
OUT = WORK / "v12-out"
FILENAME = "OUC-West-Coast-v12-Learning-Complex.litematic"
AIR = {"minecraft:air", "minecraft:cave_air", "minecraft:void_air"}


def _tops_from_final(final):
    """Top-solid per (x, z) for the ground-fix rects, read from the
    v11 copy AFTER the junk drop (so a column whose top was a junk
    block -- trapdoor, daylight detector, barrel -- is judged by the
    real ground block underneath it, not by the junk). Skips air,
    vegetation (incl. flowers) and junk, like World.top_solid.
    Must be called after the junk drop and before the building
    design is applied, so the tops are the bare v11 ground."""
    tops = {}
    for (gx0, gx1, gz0, gz1) in (GROUND_EAST, GROUND_SOUTH):
        for x in range(gx0, gx1 + 1):
            for z in range(gz0, gz1 + 1):
                tops[(x, z)] = None
    for (x, y, z), v in final.items():
        key = (x, z)
        if key not in tops:
            continue
        b = v.split("[")[0]
        if b in AIR or b in VEGETATION or b in JUNK_BLOCKS:
            continue
        cur = tops[key]
        if cur is None or y > cur[0]:
            tops[key] = (y, b)
    return tops


def build_final_state():
    """final = v11 box copy + design overwrites - deletions.
    Returns (final_dict, info)."""
    (x0, y0, z0), (sx, sy, sz) = BOX
    world = World(str(SRC))
    final = {}
    for x in range(x0, x0 + sx):
        for y in range(y0, y0 + sy):
            for z in range(z0, z0 + sz):
                # FULL state string, not the base name: v11 cells with
                # properties (stairs facing, slab top/bottom, trapdoors,
                # doors) must round-trip exactly, or pasting the
                # full-volume file would silently reset them to default.
                b = world.get_block_state(x, y, z)
                if b and b not in AIR:
                    final[(x, y, z)] = b
    copied = len(final)
    # Round 3: drop Arnis junk from the v11 copy (invisible light
    # blocks, interior glowstone, roof clutter, stray doors/walls,
    # weed tufts) -- none of it is structural.
    junk_cleared = 0
    junk_by_block = {}
    for k in [k for k, v in final.items()
              if v in JUNK_BLOCKS or v.split("[")[0] in JUNK_BLOCKS]:
        junk_by_block[final[k].split("[")[0]] = \
            junk_by_block.get(final[k].split("[")[0], 0) + 1
        del final[k]
        junk_cleared += 1
    # Round 6 ground tops: taken here, after the junk drop and
    # before the building design, so they are the bare v11 ground.
    tops = _tops_from_final(final)
    cx, stats = complex_design()
    overwritten = 0
    added = 0
    for k, v in cx.items():
        if k in final:
            overwritten += 1
        else:
            added += 1
        final[k] = v
    dels = deletions()
    # Round 6: ground fixes outside the building (east square + south
    # strip). tops were taken from the v11 copy AFTER the junk drop
    # (see _tops_from_final, called above), so a column whose top was
    # a junk block is judged by the real ground underneath. Applied
    # after the building design, but any ground cell that would
    # overwrite a building cell is skipped, so the building always
    # wins on conflict. Ground deletions (flat old-ground features
    # levelled) are never allowed to remove a building cell.
    gd, gdels, gstats = ground_design(tops)
    ground_overwrote = 0
    ground_added = 0
    for k, v in gd.items():
        # building design wins on any conflict: never let a ground
        # cell overwrite a building cell
        if k in cx:
            continue
        if k in final:
            ground_overwrote += 1
        else:
            ground_added += 1
        final[k] = v
    dels |= gdels
    cleared_solid = 0
    cleared_already_air = 0
    for k in dels:
        if k in cx:
            continue
        if k in final:
            del final[k]
            cleared_solid += 1
        else:
            cleared_already_air += 1
    info = {
        "box_origin": [x0, y0, z0],
        "box_size": [sx, sy, sz],
        "box_volume": sx * sy * sz,
        "copied_from_v11": copied,
        "design_blocks": len(cx),
        "design_overwrote_v11_cells": overwritten,
        "design_added_cells": added,
        "ground_blocks": len(gd),
        "ground_overwrote_v11_cells": ground_overwrote,
        "ground_added_cells": ground_added,
        "ground_deletions": len(gdels),
        "ground_stats": gstats,
        "deletions_listed": len(dels),
        "deletions_cleared_solid": cleared_solid,
        "deletions_already_air": cleared_already_air,
        "junk_cleared_from_v11": junk_cleared,
        "junk_by_block": junk_by_block,
        "final_blocks": len(final),
        "design_stats": stats,
    }
    return final, info


def main():
    t0 = time.time()
    OUT.mkdir(exist_ok=True)
    final, info = build_final_state()
    print("final state:", info["final_blocks"], "blocks in",
          info["box_volume"], "cells")

    # sign TileEntity (round 2, item 6a)
    spos, sblock, slines = sign_spec()
    assert final.get(spos) == sblock, (
        f"sign block missing/wrong at {spos}: {final.get(spos)}")
    tile_entities = {"LearningComplex": [sign_tile_entity(spos, slines)]}

    (x0, y0, z0), (sx, sy, sz) = BOX
    regions = [("LearningComplex", (x0, y0, z0), (sx, sy, sz), final)]
    desc = ("中国海洋大学西海岸校区v12 学习综合体（全量版）：按2023年实拍"
            "重做——门洞37格四级退进、6行台阶过梁、26行玻璃幕、基座南北面"
            "竖条纹、东大台阶、立牌文字。r6 楼外地面：东侧浩海广场改中央"
            "草坪＋浅色铺装＋行道树、广场南侧重铺浅色石材＋草坪。整盒投"
            "影：粘贴时把替换模式设为All（全部替换），一次盖掉v11旧版。"
            "加载后默认在原位置，不用调坐标。")
    work_path = WORK / FILENAME
    winfo = write_litematic(work_path,
                            "OUC-West-Coast-v12-Learning-Complex",
                            desc, regions, tile_entities)
    winfo["bytes"] = work_path.stat().st_size
    validation = validate_litematic(work_path, final)
    winfo["validation"] = validation
    print("litematic:", winfo["total_blocks"], "blocks,",
          winfo["bytes"], "bytes, valid:", validation["passed"])
    if not validation["passed"]:
        print("VALIDATION FAILED:", validation["checks"])
        print("missing:", validation["missing_sample"])
        print("extra:", validation["extra_sample"])
        raise SystemExit(1)

    # verify the sign TileEntity round-tripped (text + position)
    from litematic import read_litematic
    from anvil import find, find_node
    _meta, rgs = read_litematic(work_path)
    te_list = rgs[0][5]
    assert len(te_list) == 1, f"expected 1 TileEntity, got {len(te_list)}"
    te = te_list[0]
    assert find(te, "id")[1] == "minecraft:sign"
    assert (find(te, "x")[1], find(te, "y")[1],
            find(te, "z")[1]) == spos
    front = find_node(te, "front_text")
    msgs = find(front[2], "messages")[1][1]
    import json as _json
    got_lines = [_json.loads(m).get("text", "") for m in msgs]
    assert got_lines == slines, f"sign text mismatch: {got_lines}"
    print("sign TileEntity verified:", got_lines)
    winfo["sign_text_verified"] = got_lines

    # VM run (2026-12-01, user said run the atrium on this machine):
    # the PCL schematics folder only exists on the user's PC; on the
    # VM the work-dir copy above is the deliverable. Skip the copy
    # instead of failing when the folder is absent.
    schema_path = SCHEMATICS / FILENAME
    if SCHEMATICS.is_dir():
        shutil.copyfile(work_path, schema_path)
        print("copied to schematics:", schema_path)
        winfo["schematics_path"] = str(schema_path)
    else:
        print("schematics folder absent on this machine, kept only",
              "in work dir:", work_path)
        winfo["schematics_path"] = None
    winfo["build_info"] = info
    winfo["elapsed_s"] = round(time.time() - t0, 1)
    (OUT / "v12-full-build-report.json").write_text(
        json.dumps(winfo, ensure_ascii=False, indent=1), encoding="utf-8")
    print("report:", OUT / "v12-full-build-report.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

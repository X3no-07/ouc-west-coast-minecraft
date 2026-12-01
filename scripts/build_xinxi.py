#!/usr/bin/env python3
"""Build the two Information-Building fix projections (v12 neighbours).

Mirrors build_full_v12.py: for each box, copy the v11 cells, drop
Arnis junk, apply the design dict, apply the deletions, and write
one full-volume .litematic (paste-All replaces v11 exactly inside
the box; nothing outside the box is touched -- in particular the
v12 Learning-Complex box is never read or written).

VM local only: writes the .litematic files to the work dir and a
build report to v12-out/. No PC copy (the schematics folder is on
the user's PC; the parent agent transfers the files when the
tunnel is up).

Run: python3 build_xinxi.py
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from design_v12 import JUNK_BLOCKS  # noqa: E402
from design_xinxi import (BOX_N, BOX_S, V12_BOX, north_design,  # noqa: E402
                          sign_spec, south_design)
from finish_world import World  # noqa: E402
from litematic import (read_litematic, sign_tile_entity,  # noqa: E402
                       validate_litematic, write_litematic)

WORK = HERE
SRC = WORK / "staging-v11" / "OUC-West-Coast-v11"
OUT = WORK / "v12-out"
AIR = {"minecraft:air", "minecraft:cave_air", "minecraft:void_air"}

JOBS = [
    ("N", "OUC-West-Coast-v12-Xinxi-North.litematic",
     "OUC-West-Coast-v12-Xinxi-North", BOX_N, north_design,
     "中国海洋大学西海岸校区v12 信息楼北楼：按实拍重做——深灰竖条"
     "立面＋玻璃幕、东块削平到5层、东块屋顶长玻璃天窗、广场行道树。"
     "整盒投影：粘贴时把替换模式设为All（全部替换），一次盖掉v11旧版。"
     "加载后默认在原位置，不用调坐标。只改北楼盒子，不碰学习综合体。",
     None),
    ("S", "OUC-West-Coast-v12-Xinxi-South.litematic",
     "OUC-West-Coast-v12-Xinxi-South", BOX_S, south_design,
     "中国海洋大学西海岸校区v12 信息楼南楼：按实拍重做——深灰竖条"
     "立面＋玻璃幕、金字“信息楼（南楼）”、补齐东边合上回字形、中庭"
     "玻璃顶＋斜撑连廊、蓝色平顶、广场行道树。整盒投影：粘贴时把"
     "替换模式设为All（全部替换），一次盖掉v11旧版。加载后默认在原"
     "位置，不用调坐标。只改南楼盒子，不碰学习综合体。",
     "signs"),
]


def build_one(world, box, design_fn):
    (x0, y0, z0), (sx, sy, sz) = box
    final = {}
    for x in range(x0, x0 + sx):
        for y in range(y0, y0 + sy):
            for z in range(z0, z0 + sz):
                b = world.get_block_state(x, y, z)
                if b and b not in AIR:
                    final[(x, y, z)] = b
    copied = len(final)
    junk_cleared = 0
    for k in [k for k, v in final.items()
              if v in JUNK_BLOCKS or v.split("[")[0] in JUNK_BLOCKS]:
        del final[k]
        junk_cleared += 1
    design, dels, stats = design_fn(world)
    overwritten = added = 0
    for k, v in design.items():
        if k in final:
            overwritten += 1
        else:
            added += 1
        final[k] = v
    cleared_solid = 0
    for k in dels:
        if k in design:      # design wins (e.g. the new east-block roof)
            continue
        if k in final:
            del final[k]
            cleared_solid += 1
    info = {
        "box_origin": [x0, y0, z0],
        "box_size": [sx, sy, sz],
        "box_volume": sx * sy * sz,
        "copied_from_v11": copied,
        "junk_cleared_from_v11": junk_cleared,
        "design_blocks": len(design),
        "design_overwrote_v11_cells": overwritten,
        "design_added_cells": added,
        "deletions_listed": len(dels),
        "deletions_cleared_solid": cleared_solid,
        "final_blocks": len(final),
        "design_stats": stats,
    }
    return final, info


def main():
    t0 = time.time()
    OUT.mkdir(exist_ok=True)
    world = World(str(SRC))
    report = {"jobs": {}}
    for tag, filename, lname, box, design_fn, desc, extra in JOBS:
        final, info = build_one(world, box, design_fn)
        print(f"[{tag}] final state: {info['final_blocks']} blocks in "
              f"{info['box_volume']} cells")
        tile_entities = None
        if extra == "signs":
            tes = []
            for pos, block, lines in sign_spec():
                assert final.get(pos) == block, (
                    f"sign block missing/wrong at {pos}: {final.get(pos)}")
                tes.append(sign_tile_entity(pos, lines, color="yellow"))
            tile_entities = {"XinxiS": tes}
            print(f"[{tag}] sign TileEntities: {len(tes)}")
        (x0, y0, z0), (sx, sy, sz) = box
        regions = [(f"Xinxi{tag}", (x0, y0, z0), (sx, sy, sz), final)]
        path = WORK / filename
        winfo = write_litematic(path, lname, desc, regions,
                                tile_entities)
        winfo["bytes"] = path.stat().st_size
        validation = validate_litematic(path, final)
        winfo["validation"] = validation
        print(f"[{tag}] litematic: {winfo['total_blocks']} blocks, "
              f"{winfo['bytes']} bytes, valid: {validation['passed']}")
        if not validation["passed"]:
            print("VALIDATION FAILED:", validation["checks"])
            print("missing:", validation["missing_sample"])
            print("extra:", validation["extra_sample"])
            raise SystemExit(1)
        if extra == "signs":
            from anvil import find, find_node
            _meta, rgs = read_litematic(path)
            te_list = rgs[0][5]
            assert len(te_list) == 7, (
                f"expected 7 sign TileEntities, got {len(te_list)}")
            for te, (pos, _b, lines) in zip(te_list, sign_spec()):
                assert find(te, "id")[1] == "minecraft:sign"
                assert (find(te, "x")[1], find(te, "y")[1],
                        find(te, "z")[1]) == pos
                front = find_node(te, "front_text")
                msgs = find(front[2], "messages")[1][1]
                got = [json.loads(m).get("text", "") for m in msgs]
                assert got[:1] == lines, (
                    f"sign text mismatch at {pos}: {got}")
            print(f"[{tag}] sign TileEntities verified:",
                  "".join(lines[0] for _p, _b, lines in sign_spec()))
        winfo["build_info"] = info
        report["jobs"][tag] = winfo
    report["elapsed_s"] = round(time.time() - t0, 1)
    (OUT / "v12-xinxi-build-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print("report:", OUT / "v12-xinxi-build-report.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

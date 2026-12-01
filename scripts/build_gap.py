#!/usr/bin/env python3
"""Build the gap projection OUC-West-Coast-v12-Gap.litematic.

Base = v11 world + the three building .litematic files overlaid in
the overlap (NOT staging-overall, so a stale test world cannot leak
in). Junk blocks are dropped, the gap design is applied, deletions
are applied with design winning, then the three regions are written
as one .litematic and validated against the merged cell dict.

The south building's 7 gold-character sign TileEntities sit inside
GapMain (1025,-40..-34,775); they are carried from the south file
into the gap file so pasting the gap never blanks the signs.

Assertions (fail the build if any trips):
  * no gap cell inside the v12 complex box;
  * no design/deletion cell inside a building part at y >= -46
    unless the base cell there was blue concrete (the only allowed
    in-part above-ground change is replacing/removing cross cells);
  * the gap file == the merged design dict (validate_litematic).
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from design_gap import REGIONS, gap_design, V12_BOX  # noqa: E402
from design_v12 import JUNK_BLOCKS  # noqa: E402
from design_xinxi import N_PARTS, S_PARTS  # noqa: E402
from finish_world import World  # noqa: E402
from litematic import (  # noqa: E402
    read_litematic, validate_litematic, write_litematic)
from anvil import find  # noqa: E402

V11_WORLD = HERE / "staging-v11" / "OUC-West-Coast-v11"
AIR_SET = {"minecraft:air", "minecraft:cave_air", "minecraft:void_air"}
COMPLEX_FILE = HERE / "OUC-West-Coast-v12-Learning-Complex.litematic"
NORTH_FILE = HERE / "OUC-West-Coast-v12-Xinxi-North.litematic"
SOUTH_FILE = HERE / "OUC-West-Coast-v12-Xinxi-South.litematic"
OUT = HERE / "OUC-West-Coast-v12-Gap.litematic"

DESCRIPTION = ("中国海洋大学西海岸校区v12 缝隙填补：学习综合体与信息楼北楼/南楼之"
               "间的空带——按航拍补南北向行车道＋行道树、草坪条带、南楼前小树灌木岗亭、"
               "路灯，去掉v11蓝十字，中段地面找平到y-47。整盒投影：粘贴时把替换模式设为"
               "All（全部替换）。先贴三栋楼（综合体、北楼、南楼），最后再贴缝。只改缝的盒"
               "子，不碰三栋楼的地上部分。")


def _in_box(p, origin, size):
    (x0, y0, z0), (sx, sy, sz) = origin, size
    x, y, z = p
    return (x0 <= x < x0 + sx and y0 <= y < y0 + sy
            and z0 <= z < z0 + sz)


def _in_part(x, z, parts):
    for p in parts.values():
        if p["x0"] <= x <= p["x1"] and p["z0"] <= z <= p["z1"]:
            return True
    return False


def _load_overlay(path):
    """Return (cells, tile_entities) from a building .litematic."""
    meta, regs = read_litematic(path)
    cells = {}
    tes = []
    for _name, _origin, _size, _pal, blocks, te_list in regs:
        cells.update(blocks)
        tes.extend(te_list)
    return cells, tes


def _base_name(state):
    return state.split("[")[0] if state else None


def main():
    t0 = time.time()
    world = World(V11_WORLD)
    overlays = []
    all_tes = []
    for path in (COMPLEX_FILE, NORTH_FILE, SOUTH_FILE):
        cells, tes = _load_overlay(path)
        overlays.append(cells)
        all_tes.extend(tes)
        print(f"overlay {Path(path).name}: {len(cells)} cells, "
              f"{len(tes)} tile entities")

    regions_out = []
    tile_entities = {}
    merged = {}
    report = {"regions": {}, "total_cells": 0}
    for tag, (origin, size) in REGIONS.items():
        # base: v11 cells in the box, junk dropped, then building
        # overlays (only cells inside this box).
        base = {}
        x0, y0, z0 = origin
        sx, sy, sz = size
        for x in range(x0, x0 + sx):
            for z in range(z0, z0 + sz):
                for y in range(y0, y0 + sy):
                    b = world.get_block_state(x, y, z)
                    if not b or b in AIR_SET:
                        continue
                    if b in JUNK_BLOCKS or _base_name(b) in JUNK_BLOCKS:
                        continue
                    base[(x, y, z)] = b
        for cells in overlays:
            for pos, b in cells.items():
                if _in_box(pos, origin, size):
                    if not b or b in AIR_SET:
                        continue
                    if b in JUNK_BLOCKS or _base_name(b) in JUNK_BLOCKS:
                        continue
                    base[pos] = b
        print(f"{tag}: base {len(base)} cells "
              f"(v11 + building overlay, junk dropped)")

        design, dels, stats = gap_design(base, tag)
        # design wins over deletions
        dels = {p for p in dels if p not in design}
        # --- protection assertions ---
        for p, b in design.items():
            x, y, z = p
            if _in_box(p, V12_BOX[0], V12_BOX[1]):
                raise AssertionError(f"design cell {p} inside v12 box")
            if y >= -46 and (_in_part(x, z, N_PARTS)
                             or _in_part(x, z, S_PARTS)):
                if _base_name(base.get(p)) != "minecraft:blue_concrete":
                    raise AssertionError(
                        f"design cell {p} ({b}) inside a building part "
                        f"at y>=-46 without a blue base cell")
        for p in dels:
            x, y, z = p
            if _in_box(p, V12_BOX[0], V12_BOX[1]):
                raise AssertionError(f"deletion {p} inside v12 box")
            if y >= -46 and (_in_part(x, z, N_PARTS)
                             or _in_part(x, z, S_PARTS)):
                if _base_name(base.get(p)) != "minecraft:blue_concrete":
                    raise AssertionError(
                        f"deletion {p} inside a building part at "
                        f"y>=-46 without a blue base cell")
        # --- apply ---
        final = dict(base)
        for p in dels:
            final.pop(p, None)
        final.update(design)
        # tile entities whose blocks fall in this region
        tes_here = [te for te in all_tes
                    if _in_box((find(te, "x")[1], find(te, "y")[1],
                                find(te, "z")[1]), origin, size)]
        tile_entities[tag] = tes_here
        regions_out.append((tag, origin, size, final))
        merged.update(final)
        report["regions"][tag] = {
            "origin": origin, "size": size,
            "base_cells": len(base),
            "design_cells": len(design),
            "deleted_cells": len(dels),
            "final_cells": len(final),
            "tile_entities": len(tes_here),
            "stats": stats,
        }
        print(f"{tag}: design {len(design)} cells, deleted {len(dels)}, "
              f"final {len(final)}, TEs {len(tes_here)}")
        for k, v in sorted(stats.items()):
            print(f"    {k}: {v}")

    info = write_litematic(OUT, "OUC-West-Coast-v12-Gap", DESCRIPTION,
                           regions_out, tile_entities=tile_entities)
    validate_litematic(OUT, merged)
    report["file"] = str(OUT)
    report["total_cells"] = info["total_blocks"]
    report["total_volume"] = info["total_volume"]
    report["seconds"] = round(time.time() - t0, 1)
    (HERE / "v12-out" / "gap-build-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2))
    print(f"WROTE {OUT} ({info['total_blocks']} blocks, "
          f"{report['seconds']} s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

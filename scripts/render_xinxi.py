#!/usr/bin/env python3
"""Information Building (north / south) re-renders from the fixed
test world (v11 + both neighbour projections, paste-All).

Outputs to v12-out/:
  iso4_xinxi-north_{SE,SW,NW,NE}.png   (4 directions, north building)
  iso4_xinxi-south_{SE,SW,NW,NE}.png   (4 directions, south building)
  elev_xinxi-north-south.png           (north building, south/front face)
  elev_xinxi-north-west.png            (north building, west face)
  elev_xinxi-south-north.png           (south building, north face --
                                        the photo 01 view)
  elev_xinxi-south-east.png            (south building, east face)
plus v12-out/v12-xinxi-renders.json listing them.

Run: python3 render_xinxi.py   (after check_1000_neighbors.py, which
builds staging-xinxi-test)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from finish_world import World  # noqa: E402
from render_v11_iso4 import DIRS, iso4  # noqa: E402
from render_v5 import TopMaps  # noqa: E402
from elevation_v12 import draw, raycast  # noqa: E402
import elevation_v12  # noqa: E402

# elevation_v12's SEE_THROUGH predates 1.21: short_grass (the 1.21
# name for grass tufts) is not in it, so the plaza grass renders
# magenta and blocks the ray. Light blocks (v11 Arnis junk) are
# invisible in-game and must not block it either. Local override
# only -- elevation_v12.py itself is untouched.
elevation_v12.SEE_THROUGH = (elevation_v12.SEE_THROUGH
                             | {"minecraft:short_grass",
                                "minecraft:light"})

TEST = HERE / "staging-xinxi-test" / "OUC-West-Coast-xinxi-test"
OUT = HERE / "v12-out"

# padded bboxes: building + front plaza (trees) + surroundings
NORTH_BBOX = (1005, 528, 1105, 620)
SOUTH_BBOX = (975, 768, 1078, 860)


def main():
    OUT.mkdir(exist_ok=True)
    tm = TopMaps(str(TEST))
    world = World(str(TEST))
    rendered = {}

    for key, (title, (x0, z0, x1, z1)) in {
            "xinxi-north": ("信息楼北楼", NORTH_BBOX),
            "xinxi-south": ("信息楼南楼", SOUTH_BBOX)}.items():
        for dname, (vx, vz, dlabel) in DIRS.items():
            img = iso4(tm, x0, z0, x1, z1,
                       f"{title}（{dlabel}）",
                       "按实拍图重做 · 未导入 · 测试世界",
                       vx, vz, dname)
            p = OUT / f"iso4_{key}_{dname}.png"
            img.save(p)
            rendered[f"iso4_{key}_{dname}"] = str(p)
            print("rendered", p, img.size)

    # ---- flat elevations (raycast; trees are see-through)
    # north building, south/front face: ray from z=640 northward.
    # The stop must lie PAST the face (z608), or range() never
    # reaches it -- the same off-by-one that broke the first run.
    cols = list(range(1014, 1098))
    ys = list(range(-49, -13))
    g = raycast(world, "z", cols, None, ys, 640, -1, 600)
    p = OUT / "elev_xinxi-north-south.png"
    draw(g, cols, ys, "信息楼北楼 南立面（正视，前广场一侧）", p)
    rendered["elev_xinxi-north-south"] = str(p)

    # north building, west face: ray from x=1000 eastward, past x1014
    cols = list(range(536, 609))
    g = raycast(world, "x", cols, None, ys, 1000, 1, 1020)
    p = OUT / "elev_xinxi-north-west.png"
    draw(g, cols, ys, "信息楼北楼 西立面（正视）", p)
    rendered["elev_xinxi-north-west"] = str(p)

    # south building, north face (the photo 01 view): ray from
    # z=750 southward, past z776
    cols = list(range(984, 1071))
    g = raycast(world, "z", cols, None, ys, 750, 1, 785)
    p = OUT / "elev_xinxi-south-north.png"
    draw(g, cols, ys, "信息楼南楼 北立面（正视，照片 01 视角）", p)
    rendered["elev_xinxi-south-north"] = str(p)

    # south building, east face: ray from x=1090 westward, past x1070
    cols = list(range(776, 853))
    g = raycast(world, "x", cols, None, ys, 1090, -1, 1065)
    p = OUT / "elev_xinxi-south-east.png"
    draw(g, cols, ys, "信息楼南楼 东立面（正视）", p)
    rendered["elev_xinxi-south-east"] = str(p)

    (OUT / "v12-xinxi-renders.json").write_text(
        json.dumps({"world": str(TEST), "renders": rendered},
                   ensure_ascii=False, indent=1), encoding="utf-8")
    print("renders:", OUT / "v12-xinxi-renders.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

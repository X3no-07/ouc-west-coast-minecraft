#!/usr/bin/env python3
"""v12: generate the Learning-Complex .litematic projection file from the
design (design_v12.py) and validate it by reading it back from disk.

Runs on the user's PC. Writes the .litematic both to the work dir and to
the PCL schematics folder, plus v12-litematic-report.json in v12-out/.
"""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from design_v12 import ALL_REGIONS as REGIONS, complex_design  # noqa: E402
from litematic import validate_litematic, write_litematic  # noqa: E402

WORK = HERE
# 本地 schematics 文件夹：按需改成自己的路径，例如
# Path(r"C:\Users\<你>\Desktop\Games\.minecraft\versions\26.2-Fabric 0.19.3\schematics")
SCHEMATICS = Path("schematics")
OUT = WORK / "v12-out"
FILENAME = "OUC-West-Coast-v12-Learning-Complex.litematic"


def in_box(b, origin, size):
    x0, y0, z0 = origin
    sx, sy, sz = size
    return all(0 <= (b[k] - o) < s
               for k, o, s in ((0, x0, sx), (1, y0, sy), (2, z0, sz)))


def main():
    OUT.mkdir(exist_ok=True)
    cx, stats = complex_design()
    regions = []
    assigned = 0
    for rname, origin, size in REGIONS:
        part = {(x, y, z): b for (x, y, z), b in cx.items()
                if in_box((x, y, z), origin, size)}
        assert part, f"region {rname} is empty"
        regions.append((rname, origin, size, part))
        assigned += len(part)
    assert assigned == len(cx), (
        f"complex blocks outside regions: {len(cx) - assigned}")
    print("regions:", [(r[0], len(r[3])) for r in regions])

    desc = ("中国海洋大学西海岸校区v12 学习综合体：按2023年实拍重做——"
            "四级退进深色玻璃槽带竖横框格、窄深色玻璃竖条、密竖条纹、"
            "4层石英檐口、基座密竖缝窗+玻璃湾+红横幅+玻璃雨棚、"
            "6层 I ❤️ OUC 立牌、10盏路灯、16棵树、广场同心圆铺装、"
            "南北面竖条纹+玻璃带、东面玻璃槽、屋顶天窗围边。"
            "加载后默认在原位置，不用调坐标。")
    work_path = WORK / FILENAME
    info = write_litematic(work_path, "OUC-West-Coast-v12-Learning-Complex",
                           desc, regions)
    info["bytes"] = work_path.stat().st_size
    info["validation"] = validate_litematic(work_path, cx)
    print("litematic:", info["total_blocks"], "blocks,",
          info["bytes"], "bytes, valid:",
          info["validation"]["passed"])

    schema_path = SCHEMATICS / FILENAME
    shutil.copyfile(work_path, schema_path)
    print("copied to schematics:", schema_path)
    info["schematics_path"] = str(schema_path)
    info["design_stats"] = stats
    (OUT / "v12-litematic-report.json").write_text(
        json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    print("report:", OUT / "v12-litematic-report.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

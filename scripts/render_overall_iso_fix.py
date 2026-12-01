#!/usr/bin/env python3
"""Re-render the overall SW iso with the Learning-Complex west-portal
overlay (same construction as apply_and_render_v12.py item D9).
The column pass cannot see recessed west faces, so they show as a
white void without the overlay. World is the already-pasted test
world from render_overall.py; nothing is re-pasted here.
Run: python3 render_overall_iso_fix.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from design_v12 import complex_design  # noqa: E402
from render_v5 import TopMaps  # noqa: E402
from render_v11_iso4 import iso4  # noqa: E402

DST = HERE / "staging-overall" / "OUC-West-Coast-overall"
OUT = HERE / "v12-out"
X0, Z0, X1, Z1 = 950, 500, 1360, 880

design, _stats = complex_design()
overlay = [(x, y, z, b) for (x, y, z), b in sorted(
    design.items(), key=lambda kv: -kv[0][0])
    if x in (1158, 1159, 1160) and -35 <= y <= -17
    and 662 <= z <= 734]
print("portal overlay cells:", len(overlay), flush=True)

tm = TopMaps(DST)
img = iso4(tm, X0, Z0, X1, Z1, "三栋楼整体等轴：学习综合体 v12＋信息楼北楼＋信息楼南楼",
           f"X {X0}–{X1}，Z {Z0}–{Z1}｜v11 底图＋三个 v12 投影贴合",
           -1, 1, "西南看", overlays=overlay)
p = OUT / "overall_iso_SW.png"
img.save(p)
print("saved", p, img.size, flush=True)

#!/usr/bin/env python3
"""v12 runner (round 7, atrium): build the FULL-VOLUME .litematic
(including the atrium interior), then apply+render the test world
(paste-All simulation + checklist incl. the atrium checks), then the
elevations, then the atrium interior renders.
One-shot; called by the scheduled task MuseOucV12Atrium via
run_with_log.py. Writes v12-out/RUN_DONE_ATRIUM.json (or
RUN_FAILED_ATRIUM.json) at the end.
"""
import json
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE / "v12-out"


def main():
    t0 = time.time()
    OUT.mkdir(exist_ok=True)
    try:
        import build_full_v12
        import apply_and_render_v12
        import elevation_v12
        import render_atrium
        build_full_v12.main()
        apply_and_render_v12.main()
        elevation_v12.main()
        render_atrium.main()
    except Exception:
        (OUT / "RUN_FAILED_ATRIUM.json").write_text(json.dumps({
            "status": "failed",
            "elapsed_s": round(time.time() - t0, 1),
            "traceback": traceback.format_exc(),
        }, ensure_ascii=False, indent=1), encoding="utf-8")
        print("RUN FAILED")
        return 1
    (OUT / "RUN_DONE_ATRIUM.json").write_text(json.dumps({
        "status": "done",
        "elapsed_s": round(time.time() - t0, 1),
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    print("RUN DONE in", round(time.time() - t0, 1), "s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

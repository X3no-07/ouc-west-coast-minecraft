#!/usr/bin/env python3
"""v12 runner (round 2): build the FULL-VOLUME .litematic, then apply+
render the test world (paste-All simulation), then the elevations.
One-shot; called by the scheduled task MuseOucV12 via run_with_log.py.
Writes v12-out/RUN_DONE.json (or RUN_FAILED.json) at the end.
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
        build_full_v12.main()
        apply_and_render_v12.main()
        elevation_v12.main()
    except Exception:
        (OUT / "RUN_FAILED.json").write_text(json.dumps({
            "status": "failed",
            "elapsed_s": round(time.time() - t0, 1),
            "traceback": traceback.format_exc(),
        }, ensure_ascii=False, indent=1), encoding="utf-8")
        print("RUN FAILED")
        return 1
    (OUT / "RUN_DONE.json").write_text(json.dumps({
        "status": "done",
        "elapsed_s": round(time.time() - t0, 1),
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    print("RUN DONE in", round(time.time() - t0, 1), "s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

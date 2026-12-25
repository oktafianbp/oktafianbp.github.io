"""Headless runner for blender_cad_pipeline.ipynb inside Google Colab CPU runtime.

Invoked via:
  wsl colab exec -s cad-repro -f <repo>/tools/colab/run_colab_headless.py

Executes every code cell of /content/blender_cad_pipeline.ipynb sequentially with
COLAB_HEADLESS=1, fail-fast on any error, and confirms that both
/content/cad_work/colab_audit_report.json and
/content/cad_work/cad_glbs_linux_repro.zip exist.
"""
from __future__ import annotations

import json
import os
import pathlib
import traceback

NB_PATH = pathlib.Path("/content/blender_cad_pipeline.ipynb")


def main() -> int:
    os.environ["COLAB_HEADLESS"] = "1"
    if not NB_PATH.is_file():
        raise RuntimeError(f"Notebook not found at {NB_PATH}")

    nb = json.loads(NB_PATH.read_text(encoding="utf-8"))
    ns: dict = {"__name__": "__main__"}
    code_cells = [c for c in nb.get("cells", []) if c.get("cell_type") == "code"]
    print(f"[RUNNER] Executing {len(code_cells)} code cells from {NB_PATH} with COLAB_HEADLESS=1", flush=True)

    for idx, cell in enumerate(code_cells, start=1):
        cid = cell.get("id", f"cell-{idx}")
        src = "".join(cell.get("source", []))
        print(f"\n=== [{idx}/{len(code_cells)}] {cid} ===", flush=True)
        try:
            code = compile(src, f"<colab:{cid}>", "exec")
            exec(code, ns)
        except Exception as exc:
            print(f"[FAIL] Cell {cid} raised an exception:", flush=True)
            traceback.print_exc()
            raise RuntimeError(f"Cell {cid} failed: {exc}") from exc

    report_path = pathlib.Path("/content/cad_work/colab_audit_report.json")
    zip_path = pathlib.Path("/content/cad_work/cad_glbs_linux_repro.zip")
    if not report_path.is_file() or not zip_path.is_file():
        raise RuntimeError("Expected output artifacts missing after notebook run.")

    print(
        f"\n[RUNNER PASS] All {len(code_cells)} cells passed. "
        f"Report={report_path.stat().st_size} B, Archive={zip_path.stat().st_size / 1024.0:.1f} KB",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

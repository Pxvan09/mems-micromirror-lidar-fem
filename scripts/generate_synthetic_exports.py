"""
Regenerate every synthetic COMSOL-export-format CSV for design T1.

    python scripts/generate_synthetic_exports.py

Outputs land in data/synthetic/ with the exact column schema a real COMSOL
6.4 "Export > Table" would produce (see docs/comsol_export_format.md) —
swap in real exports with the same columns and the rest of the pipeline
runs unchanged.
"""
from __future__ import annotations

import pathlib
import time

from micromirror_fem.io.specs import load_specs
from micromirror_fem.generator import generate_all

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT_DIR   = REPO_ROOT / "data" / "synthetic"


def main() -> None:
    t0 = time.time()
    specs = load_specs()
    generate_all(OUT_DIR, specs)
    print(f"[{time.strftime('%H:%M:%S')}] Generated 5 CSVs in {OUT_DIR} "
         f"({time.time()-t0:.2f}s)")
    for f in sorted(OUT_DIR.glob("*.csv")):
        print(f"  - {f.name}")


if __name__ == "__main__":
    main()

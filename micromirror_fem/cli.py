"""Installed command-line entry points."""
from __future__ import annotations
import pathlib
from micromirror_fem.generator import generate_all
from micromirror_fem.io.specs import load_specs

def generate() -> None:
    root=pathlib.Path.cwd(); out=root/'data'/'synthetic'; generate_all(out, load_specs()); print(f"Generated validation CSVs -> {out}")

def run() -> None:
    # Import after installation so the runner remains one canonical implementation.
    from scripts.run_full_analysis import main
    main()

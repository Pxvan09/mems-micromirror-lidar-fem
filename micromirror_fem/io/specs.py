"""
Loader for ``data/fem_specs.yaml`` — the single source of truth for design
T1's simulated numbers plus the external literature comparison design.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import pathlib
import yaml

_DEFAULT_PATH = (pathlib.Path(__file__).resolve().parents[2]
                  / "data" / "fem_specs.yaml")

_REQUIRED_SECTIONS = (
    "device", "modal_T1", "static_T1", "capacitance_T1",
    "transient_T1", "tolerance_T1", "literature_comb_drive_AVC",
)


@dataclass(frozen=True)
class Specs:
    raw: dict = field(repr=False)

    @property
    def device(self) -> dict:            return self.raw["device"]
    @property
    def modal(self) -> dict:              return self.raw["modal_T1"]
    @property
    def static(self) -> dict:             return self.raw["static_T1"]
    @property
    def capacitance(self) -> dict:        return self.raw["capacitance_T1"]
    @property
    def transient(self) -> dict:          return self.raw["transient_T1"]
    @property
    def tolerance(self) -> dict:          return self.raw["tolerance_T1"]
    @property
    def literature(self) -> dict:         return self.raw["literature_comb_drive_AVC"]


def load_specs(path: str | pathlib.Path | None = None) -> Specs:
    path = pathlib.Path(path) if path else _DEFAULT_PATH
    with open(path, "r") as f:
        raw = yaml.safe_load(f)
    missing = [s for s in _REQUIRED_SECTIONS if s not in raw]
    if missing:
        raise ValueError(f"fem_specs.yaml missing required sections: {missing}")
    return Specs(raw=raw)

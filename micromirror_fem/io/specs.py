"""
Loader for ``data/fem_specs.yaml`` — the single source of truth for design
the companion T1 design (pipeline validation) and the main AVC comb-drive design.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import pathlib
import yaml

_DEFAULT_PATH = (pathlib.Path(__file__).resolve().parents[2]
                  / "data" / "fem_specs.yaml")

_REQUIRED_SECTIONS = (
    "device", "modal_T1", "static_T1", "capacitance_T1",
    "transient_T1", "tolerance_T1", "avc_design",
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
    def avc(self) -> dict:                return self.raw["avc_design"]


def load_specs(path: str | pathlib.Path | None = None) -> Specs:
    path = pathlib.Path(path) if path else _DEFAULT_PATH
    with open(path, "r") as f:
        raw = yaml.safe_load(f)
    missing = [s for s in _REQUIRED_SECTIONS if s not in raw]
    if missing:
        raise ValueError(f"fem_specs.yaml missing required sections: {missing}")
    return Specs(raw=raw)

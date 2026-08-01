"""
Fabrication-tolerance robustness study: SOI device-layer thickness sweep.

A DRIE-etched device layer's as-fabricated thickness typically varies by a
few percent wafer-to-wafer and lot-to-lot. This module fits the resonant
torsional-frequency response to thickness, reports the sensitivity in
%/µm, and propagates a specified thickness tolerance (e.g. process spec
±0.5 µm) to a resulting frequency-spread — the number a process engineer
needs to decide whether the drive electronics' PLL/lock-in bandwidth can
tolerate the as-fabricated spread without per-die trimming.
"""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np
import pandas as pd


@dataclass(frozen=True)
class ToleranceResult:
    thickness_um:      np.ndarray
    freq_hz:             np.ndarray
    slope_hz_per_um:      float
    sensitivity_pct_per_um: float
    freq_nominal_hz:         float
    thickness_nominal_um:     float
    r_squared:                  float

    def freq_spread(self, tolerance_um: float) -> tuple[float, float]:
        """Propagate a ± thickness tolerance to a frequency band (Hz)."""
        lo = self.freq_nominal_hz + self.slope_hz_per_um * (-tolerance_um)
        hi = self.freq_nominal_hz + self.slope_hz_per_um * (+tolerance_um)
        return (lo, hi)


def analyze_tolerance_sweep(df: pd.DataFrame) -> ToleranceResult:
    x = df["thickness_um"].to_numpy()
    y = df["torsional_freq_hz"].to_numpy()

    p, cov = np.polyfit(x, y, 1, cov=True)
    slope, intercept = p
    y_pred = slope * x + intercept
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - y.mean()) ** 2)
    r2 = 1 - ss_res / ss_tot

    x_nom = float(np.median(x))
    f_nom = float(slope * x_nom + intercept)
    sens_pct = 100.0 * slope / f_nom

    return ToleranceResult(
        thickness_um=x, freq_hz=y,
        slope_hz_per_um=float(slope), sensitivity_pct_per_um=float(sens_pct),
        freq_nominal_hz=f_nom, thickness_nominal_um=x_nom,
        r_squared=float(r2),
    )

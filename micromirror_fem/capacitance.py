"""Differential capacitive-sensing post-processing for micromirror FEM exports."""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
import pandas as pd

@dataclass(frozen=True)
class CapacitanceResult:
    theta_deg: np.ndarray
    cap_A_fF: np.ndarray
    cap_B_fF: np.ndarray
    common_mode_fF: np.ndarray
    differential_fF: np.ndarray
    dCdtheta_A: float
    dCdtheta_B: float
    dCdiff_dtheta: float
    dCdiff_dtheta_fF_per_rad: float
    cap_A0_fF: float
    cap_B0_fF: float
    mismatch_pct: float
    dCdtheta_curve_A: np.ndarray
    dCdtheta_curve_B: np.ndarray
    dCdiff_dtheta_curve: np.ndarray


def analyze_capacitance_sweep(df: pd.DataFrame, *, n_linear_pts: int = 6) -> CapacitanceResult:
    if n_linear_pts < 2:
        raise ValueError("n_linear_pts must be >= 2")
    theta = np.asarray(df["tilt_angle_deg"], dtype=float)
    capA = np.asarray(df["cap_arm_A_fF"], dtype=float)
    capB = np.asarray(df["cap_arm_B_fF"], dtype=float)
    if len(theta) < n_linear_pts:
        raise ValueError(f"capacitance sweep needs at least {n_linear_pts} points")
    if not (np.isfinite(theta).all() and np.isfinite(capA).all() and np.isfinite(capB).all()):
        raise ValueError("capacitance sweep contains NaN/Inf")
    order = np.argsort(theta)
    theta, capA, capB = theta[order], capA[order], capB[order]
    if np.any(np.diff(theta) <= 0):
        raise ValueError("tilt_angle_deg must be unique")
    if np.any(capA <= 0) or np.any(capB <= 0):
        raise ValueError("capacitance must be positive")

    # Use the points nearest zero, not simply the first points in the file.
    idx0 = int(np.argmin(np.abs(theta)))
    nearest = np.argsort(np.abs(theta - theta[idx0]))[:n_linear_pts]
    nearest = np.sort(nearest)
    pA = np.polyfit(theta[nearest], capA[nearest], 1)
    pB = np.polyfit(theta[nearest], capB[nearest], 1)
    diff = capA - capB
    cm = 0.5 * (capA + capB)
    pD = np.polyfit(theta[nearest], diff[nearest], 1)

    cap_A0 = float(np.interp(0.0, theta, capA))
    cap_B0 = float(np.interp(0.0, theta, capB))
    mismatch = 100.0 * abs(cap_A0 - cap_B0) / (0.5 * (cap_A0 + cap_B0))
    dA = np.gradient(capA, theta)
    dB = np.gradient(capB, theta)
    dD = np.gradient(diff, theta)
    dD_deg = float(pD[0])

    return CapacitanceResult(
        theta, capA, capB, cm, diff, float(pA[0]), float(pB[0]), dD_deg,
        dD_deg * 180.0 / np.pi, cap_A0, cap_B0, float(mismatch), dA, dB, dD
    )

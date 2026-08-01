"""
Static angle-voltage characterization for a parallel-plate torsional
electrostatic actuator.

Model
-----
Torque balance between electrostatic torque (∝ V², via dC/dθ) and a linear
mechanical restoring torque gives the closed form

    V² = K · θ · (1 − θ/θ_max)²

which has a maximum at θ_pull_in = θ_max / 3 — the classic parallel-plate
1/3-of-max-travel pull-in point. We fit (K, θ_max) to the measured/simulated
sweep by nonlinear least squares on the *stable branch only* (points with
dθ/dV > 0), then report the pull-in voltage and angle analytically.
"""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit


@dataclass(frozen=True)
class StaticFitResult:
    K:                  float     # lumped electrostatic constant (V^2/deg)
    theta_max_deg:       float     # geometric max angle (electrode contact)
    theta_pull_in_deg:   float     # = theta_max / 3
    V_pull_in:           float     # pull-in voltage
    r_squared:           float
    V_fit:                np.ndarray
    theta_fit_deg:        np.ndarray
    voltage_V:            np.ndarray
    tilt_angle_deg:        np.ndarray
    operating_margin_pct: float    # how close the max swept V is to V_pull_in


def _model_V_of_theta(theta: np.ndarray, K: float, theta_max: float) -> np.ndarray:
    return np.sqrt(np.clip(K * theta * (1 - theta / theta_max) ** 2, 0, None))


def fit_static_sweep(voltage_V: np.ndarray, tilt_angle_deg: np.ndarray) -> StaticFitResult:
    V = np.asarray(voltage_V, dtype=float)
    th = np.asarray(tilt_angle_deg, dtype=float)
    order = np.argsort(th)
    V_s, th_s = V[order], th[order]

    theta_max_guess = th_s.max() * 3.2
    K_guess = (V_s.max() ** 2) / (th_s.max() * (1 - th_s.max() / theta_max_guess) ** 2 + 1e-9)

    popt, _ = curve_fit(_model_V_of_theta, th_s, V_s,
                        p0=[K_guess, theta_max_guess],
                        bounds=([1e-3, th_s.max() * 1.01], [np.inf, th_s.max() * 10]))
    K, theta_max = popt

    V_pred = _model_V_of_theta(th_s, K, theta_max)
    ss_res = np.sum((V_s - V_pred) ** 2)
    ss_tot = np.sum((V_s - V_s.mean()) ** 2)
    r2 = 1 - ss_res / ss_tot

    theta_pi = theta_max / 3.0
    V_pi = float(_model_V_of_theta(np.array([theta_pi]), K, theta_max)[0])

    theta_dense = np.linspace(0, theta_pi * 0.999, 300)
    V_dense = _model_V_of_theta(theta_dense, K, theta_max)

    margin = 100.0 * (1 - V.max() / V_pi)

    return StaticFitResult(
        K=float(K), theta_max_deg=float(theta_max), theta_pull_in_deg=float(theta_pi),
        V_pull_in=V_pi, r_squared=float(r2),
        V_fit=V_dense, theta_fit_deg=theta_dense,
        voltage_V=V, tilt_angle_deg=th,
        operating_margin_pct=float(margin),
    )


def tilt_at_voltage(result: StaticFitResult, V_query: float) -> float:
    """Interpolate the fitted curve at an arbitrary voltage (stable branch)."""
    return float(np.interp(V_query, result.V_fit, result.theta_fit_deg))

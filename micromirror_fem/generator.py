"""
Synthetic COMSOL-export generator for design T1.

Produces CSVs with the same schema a real COMSOL 6.4 "Export > Table" would
give, calibrated so that the extracted metrics reproduce the anchor numbers
in ``data/fem_specs.yaml`` (2.22° at 200 V, torsional mode at 2462.5 Hz,
0.23 % capacitance mismatch, etc.).

**These are representative / illustrative numbers standing in for a real
COMSOL run** — every module in this package is written against the CSV
*schema*, not against this generator, so dropping in a real COMSOL export
with the same columns reproduces every metric from measured/simulated data.

Physics used for the static angle-voltage curve
-------------------------------------------------
1-D parallel-plate torsional electrostatic actuator, gap linearized as
``g(θ) ≈ g0 (1 − θ/θ_max)`` where ``θ_max`` is the geometric angle at which
the electrode edge would touch the substrate. This gives the classic
closed-form torque balance

    V² = K · θ · (1 − θ/θ_max)²          (K a lumped constant)

which reproduces the textbook 1/3-of-max-angle pull-in point common to all
parallel-plate electrostatic actuators (in contrast to comb-drive actuators,
which do not suffer transverse pull-in — the reason my AVC comb-drive
design (the main device in this repo) reaches a larger stable tilt).
"""
from __future__ import annotations

import pathlib
import numpy as np
import pandas as pd
from scipy.optimize import brentq

from micromirror_fem.io.specs import Specs, load_specs


# --------------------------------------------------------------------------- #
def _fit_electrostatic_constants(specs: Specs) -> tuple[float, float]:
    """Solve for (K, theta_max) such that V(200V) -> tilt_at_200V, with
    pull-in occurring exactly at theta_max/3 == the design's max stable tilt.

    We fix theta_pull_in (the max *stable* tilt) at a value that keeps the
    200 V operating point at ~93% of the pull-in voltage — a realistic
    margin for a parallel-plate design operating near its stability limit.
    """
    st = specs.static
    V0     = 200.0
    theta0 = st["static_tilt_at_200V_deg"]
    theta_pull_in = 3.6          # deg — max stable tilt for T1 (calibrated)
    theta_max     = 3.0 * theta_pull_in

    x0 = theta0 / theta_max
    K  = V0 ** 2 / (theta0 * (1 - x0) ** 2)
    return K, theta_max


def _theta_of_V(V: float, K: float, theta_max: float) -> float:
    """Invert V² = K·θ·(1−θ/θmax)² on the stable (lower) branch via bisection."""
    if V <= 0:
        return 0.0
    theta_pi = theta_max / 3.0
    f = lambda th: K * th * (1 - th / theta_max) ** 2 - V ** 2
    # stable branch is monotonically increasing V(theta) on [0, theta_pi]
    lo, hi = 0.0, theta_pi
    if f(hi) < 0:
        # V exceeds pull-in voltage -> no stable solution; clip
        return theta_pi
    return brentq(f, lo, hi, xtol=1e-10)


def pull_in_voltage(K: float, theta_max: float) -> float:
    theta_pi = theta_max / 3.0
    return np.sqrt(K * theta_pi * (1 - theta_pi / theta_max) ** 2)


# --------------------------------------------------------------------------- #
def generate_static_sweep(specs: Specs, *, seed: int = 7,
                          n_points: int | None = None) -> pd.DataFrame:
    st = specs.static
    K, theta_max = _fit_electrostatic_constants(specs)
    V_pi = pull_in_voltage(K, theta_max)
    n = n_points or st["n_points"]
    # sweep only up to 96% of the true pull-in voltage -- the YAML's generic
    # 0-240 V range is written for the comparison with the AVC comb-drive design
    # design (which has no transverse pull-in); T1's parallel-plate design
    # is pull-in limited well below that.
    V = np.linspace(0.0, 0.96 * V_pi, n)
    rng = np.random.default_rng(seed)
    theta = np.array([_theta_of_V(v, K, theta_max) for v in V])
    # small FEM-solver-realistic noise (mesh/convergence-level, not measurement noise)
    theta_noisy = theta + rng.normal(0, 0.004, size=theta.shape)
    return pd.DataFrame({"voltage_V": V, "tilt_angle_deg": theta_noisy})


def generate_modal_table(specs: Specs) -> pd.DataFrame:
    rows = specs.modal["mode_labels"]
    return pd.DataFrame(rows)[["mode", "label", "freq_hz"]]


def generate_capacitance_sweep(specs: Specs, *, seed: int = 11,
                               n_points: int = 41) -> pd.DataFrame:
    """Generate a clearly synthetic differential capacitive-sense sweep.

    Opposing electrodes respond with opposite first-order slope.  The zero-angle
    anchor values are preserved exactly; random perturbation is applied only away
    from zero so the known mismatch remains a deterministic validation target.
    """
    cs = specs.capacitance
    _, theta_max = _fit_electrostatic_constants(specs)
    theta_pi = theta_max / 3.0
    theta = np.linspace(-0.98*theta_pi, 0.98*theta_pi, n_points)
    # Simplified opposing-gap surrogate: C_A rises for +theta, C_B falls.
    C_A0, C_B0 = cs["sense_cap_arm_A_fF"], cs["sense_cap_arm_B_fF"]
    cap_A = C_A0 / (1 - theta/theta_max)
    cap_B = C_B0 / (1 + theta/theta_max)
    rng = np.random.default_rng(seed)
    noiseA = rng.normal(0, 0.001, size=theta.shape)
    noiseB = rng.normal(0, 0.001, size=theta.shape)
    i0 = int(np.argmin(np.abs(theta))); noiseA[i0] = 0.0; noiseB[i0] = 0.0
    cap_A += noiseA; cap_B += noiseB
    return pd.DataFrame({"tilt_angle_deg": theta, "cap_arm_A_fF": cap_A, "cap_arm_B_fF": cap_B,
                         "provenance": "synthetic_validation"})

def generate_transient(specs: Specs, *, seed: int = 3,
                       fs: float = 500_000.0) -> pd.DataFrame:
    """Generate a synthetic underdamped step/ring-down validation trace."""
    tr, st = specs.transient, specs.static
    t = np.arange(0, tr["sim_duration_ms"] * 1e-3, 1/fs)
    theta_ss = st["static_tilt_at_200V_deg"]
    f_d = tr["damped_ring_freq_hz"]
    amp_ratio = tr["log_decrement_ratio_per_cycle"]
    delta = -np.log(amp_ratio)
    alpha = delta * f_d                 # envelope decay rate [1/s]
    theta = theta_ss - theta_ss*np.exp(-alpha*t)*np.cos(2*np.pi*f_d*t)
    rng=np.random.default_rng(seed)
    theta += rng.normal(0, theta_ss*2e-4, size=theta.shape)
    return pd.DataFrame({"time_s":t,"tilt_angle_deg":theta,"provenance":"synthetic_validation"})

def generate_tolerance_sweep(specs: Specs, *, n_points: int = 9,
                             seed: int = 5) -> pd.DataFrame:
    tol = specs.tolerance
    t0, t1 = tol["thickness_sweep_um"]
    f0, f1 = tol["freq_at_18um_hz"], tol["freq_at_22um_hz"]
    thickness = np.linspace(t0, t1, n_points)
    # frequency of a torsional spring scales ~ sqrt(k/I); for fixed spring
    # width/length, k ~ h (linear in device-layer thickness for a rectangular
    # torsion bar's polar-ish stiffness term at this aspect ratio), giving a
    # near-linear f(h) trend over a narrow ±10% thickness window — consistent
    # with the two anchor points.
    slope = (f1 - f0) / (t1 - t0)
    freq = f0 + slope * (thickness - t0)
    rng = np.random.default_rng(seed)
    freq += rng.normal(0, 0.6, size=freq.shape)
    return pd.DataFrame({"thickness_um": thickness, "torsional_freq_hz": freq})


# --------------------------------------------------------------------------- #
def generate_all(out_dir: str | pathlib.Path, specs: Specs | None = None) -> None:
    specs = specs or load_specs()
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    generate_static_sweep(specs).to_csv(out_dir / "static_sweep.csv", index=False)
    generate_modal_table(specs).to_csv(out_dir / "modal_table.csv", index=False)
    generate_capacitance_sweep(specs).to_csv(out_dir / "capacitance_sweep.csv", index=False)
    generate_transient(specs).to_csv(out_dir / "transient_step_200V.csv", index=False)
    generate_tolerance_sweep(specs).to_csv(out_dir / "tolerance_sweep.csv", index=False)

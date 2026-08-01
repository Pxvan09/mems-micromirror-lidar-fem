"""
End-to-end micromirror FEM post-processing pipeline.

    python scripts/generate_synthetic_exports.py
    python scripts/run_full_analysis.py

Runs static/modal/capacitance/transient/tolerance analysis on the CSVs in
data/synthetic/ and writes 5 publication-quality figures to figures/.
"""
from __future__ import annotations

import pathlib
import time

from micromirror_fem.io.comsol_loader import (
    load_static_sweep, load_modal_table, load_capacitance_sweep,
    load_transient, load_tolerance_sweep,
)
from micromirror_fem.static import fit_static_sweep
from micromirror_fem.modal import summarize_modes
from micromirror_fem.capacitance import analyze_capacitance_sweep
from micromirror_fem.transient import analyze_transient
from micromirror_fem.tolerance import analyze_tolerance_sweep
from micromirror_fem.viz import (
    apply_style, save_fig,
    plot_static_sweep, plot_modal_spectrum, plot_capacitance,
    plot_transient, plot_tolerance,
)

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA_DIR  = REPO_ROOT / "data" / "synthetic"
FIG_DIR   = REPO_ROOT / "figures"


def _log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}")


def main() -> None:
    apply_style()

    # -- 1. Static angle-voltage + pull-in ------------------------------
    _log("Static angle-voltage sweep")
    df = load_static_sweep(DATA_DIR / "static_sweep.csv")
    static_res = fit_static_sweep(df["voltage_V"], df["tilt_angle_deg"])
    fig = plot_static_sweep(static_res,
                            title="Design T1 — static tilt angle vs actuation voltage")
    save_fig(fig, FIG_DIR / "01_static_angle_voltage")
    _log(f"  θ(200V) fit          = {static_res.theta_fit_deg[static_res.V_fit <= 200][-1]:.3f} deg")
    _log(f"  V_pull-in            = {static_res.V_pull_in:.1f} V")
    _log(f"  operating margin     = {static_res.operating_margin_pct:.1f} %")

    # -- 2. Modal spectrum -----------------------------------------------
    _log("Modal spectrum")
    df = load_modal_table(DATA_DIR / "modal_table.csv")
    modal_res = summarize_modes(df)
    fig = plot_modal_spectrum(modal_res,
                              title="Design T1 — eigenfrequency spectrum (6 modes)")
    save_fig(fig, FIG_DIR / "02_modal_spectrum")
    _log(f"  drive mode           = {modal_res.drive_mode_label} @ {modal_res.drive_freq_hz:.1f} Hz")
    _log(f"  nearest parasitic    = {modal_res.nearest_parasitic_label} "
        f"({modal_res.separation_hz:.1f} Hz away, {modal_res.separation_ratio_pct:.0f}%)")

    # -- 3. Capacitance ----------------------------------------------------
    _log("Sense-capacitance sweep")
    df = load_capacitance_sweep(DATA_DIR / "capacitance_sweep.csv")
    cap_res = analyze_capacitance_sweep(df)
    fig = plot_capacitance(cap_res,
                           title="Design T1 — differential sense capacitance")
    save_fig(fig, FIG_DIR / "03_capacitance")
    _log(f"  mismatch @ theta=0   = {cap_res.mismatch_pct:.3f} %")
    _log(f"  dDeltaC/dtheta @ 0   = {cap_res.dCdiff_dtheta:.4f} fF/deg")

    # -- 4. Transient ring-down -------------------------------------------
    _log("Transient ring-down (200 V step)")
    df = load_transient(DATA_DIR / "transient_step_200V.csv")
    tr_res = analyze_transient(df["time_s"], df["tilt_angle_deg"])
    fig = plot_transient(tr_res,
                         title="Design T1 — transient step response, 200 V")
    save_fig(fig, FIG_DIR / "04_transient_ringdown")
    _log(f"  f_damped             = {tr_res.damped_freq_hz:.1f} Hz")
    _log(f"  zeta                 = {tr_res.damping_ratio_zeta:.4f}")
    _log(f"  Q                    = {tr_res.quality_factor_Q:.2f}")
    _log(f"  settling time (2%)   = {tr_res.settling_time_2pct_s*1e3:.3f} ms")

    # -- 5. Tolerance / DoE -------------------------------------------------
    _log("SOI device-layer thickness tolerance sweep")
    df = load_tolerance_sweep(DATA_DIR / "tolerance_sweep.csv")
    tol_res = analyze_tolerance_sweep(df)
    fig = plot_tolerance(tol_res,
                         title="Design T1 — resonance sensitivity to device-layer thickness",
                         tolerance_um=0.5)
    save_fig(fig, FIG_DIR / "05_tolerance_sweep")
    _log(f"  sensitivity          = {tol_res.sensitivity_pct_per_um:.3f} %/um")

    _log(f"Done — 5 figures in {FIG_DIR}")


if __name__ == "__main__":
    main()

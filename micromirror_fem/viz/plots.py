"""Publication-grade plot templates for the micromirror FEM figures."""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np

from micromirror_fem.viz.style import PALETTE


def _annotate(ax, text: str, *, loc: str = "upper left") -> None:
    props = dict(boxstyle="round,pad=0.35", facecolor="white",
                edgecolor="#E2E8F0", alpha=0.95, linewidth=0.7)
    xy = {"upper left": (0.03, 0.97), "upper right": (0.97, 0.97),
         "lower left": (0.03, 0.03), "lower right": (0.97, 0.03)}[loc]
    ha = "left" if "left" in loc else "right"
    va = "top" if "upper" in loc else "bottom"
    ax.text(*xy, text, transform=ax.transAxes, ha=ha, va=va, fontsize=9,
            family="monospace", bbox=props, zorder=10)


# =========================================================================== #
# 1. Static angle-voltage with pull-in
# =========================================================================== #
def plot_static_sweep(fit_result, *, title: str, figsize=(9.5, 6.5)):
    r = fit_result
    fig, ax = plt.subplots(figsize=figsize)

    ax.scatter(r.voltage_V, r.tilt_angle_deg, s=22, facecolor="white",
              edgecolor=PALETTE["primary"], linewidth=1.3, zorder=3,
              label="FEM sweep points")
    ax.plot(r.V_fit, r.theta_fit_deg, color=PALETTE["fit"], lw=1.8,
           label=r"Fit: $V^2 = K\theta(1-\theta/\theta_{max})^2$"
                 f"  (R²={r.r_squared:.4f})")

    ax.axhline(r.theta_pull_in_deg, color=PALETTE["danger"], lw=1.1, ls="--",
              alpha=0.8)
    ax.axvline(r.V_pull_in, color=PALETTE["danger"], lw=1.1, ls="--", alpha=0.8)
    ax.scatter([r.V_pull_in], [r.theta_pull_in_deg], marker="*", s=260,
              color=PALETTE["accent"], edgecolor="#7A4E00", linewidth=0.8,
              zorder=5, label=f"Pull-in: {r.V_pull_in:.1f} V, {r.theta_pull_in_deg:.2f}°")

    ax.set_xlabel("Actuation voltage [V]")
    ax.set_ylabel("Static tilt angle [deg]")
    ax.set_title(title)
    ax.legend(loc="lower right")
    _annotate(ax,
             f"θ_max (geom.) = {r.theta_max_deg:.2f}°\n"
             f"θ_pull-in     = {r.theta_pull_in_deg:.2f}°\n"
             f"V_pull-in     = {r.V_pull_in:.1f} V\n"
             f"Operating margin at Vmax = {r.operating_margin_pct:.1f} %")
    return fig


# =========================================================================== #
# 2. Modal spectrum bar chart
# =========================================================================== #
def plot_modal_spectrum(summary, *, title: str, figsize=(9.5, 5.5)):
    df = summary.table
    fig, ax = plt.subplots(figsize=figsize)

    colors = []
    for lbl in df["label"]:
        if lbl == summary.drive_mode_label:
            colors.append(PALETTE["accent"])
        elif lbl == summary.nearest_parasitic_label:
            colors.append(PALETTE["danger"])
        else:
            colors.append(PALETTE["primary"])

    bars = ax.bar(df["label"], df["freq_hz"] / 1000.0, color=colors,
                 alpha=0.85, edgecolor="#1E293B", width=0.6)
    for bar, f in zip(bars, df["freq_hz"]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
               f"{f/1000:.2f} kHz", ha="center", va="bottom", fontsize=9)

    ax.set_ylabel("Eigenfrequency [kHz]")
    ax.set_title(title)
    for tick in ax.get_xticklabels():
        tick.set_rotation(20); tick.set_ha("right")

    _annotate(ax,
             f"Drive mode:      {summary.drive_mode_label}\n"
             f"                  {summary.drive_freq_hz/1000:.3f} kHz\n"
             f"Nearest parasitic: {summary.nearest_parasitic_label}\n"
             f"Separation:       {summary.separation_hz/1000:.2f} kHz "
             f"({summary.separation_ratio_pct:.0f} % of drive freq)",
             loc="upper right")
    return fig


# =========================================================================== #
# 3. Capacitance vs angle + dC/dθ
# =========================================================================== #
def plot_capacitance(cap_result, *, title: str, figsize=(11, 5.5)):
    r = cap_result
    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=figsize)

    ax0.plot(r.theta_deg, r.cap_A_fF, color=PALETTE["primary"], lw=1.6,
            marker="o", ms=3, label=f"Arm A (C₀={r.cap_A0_fF:.4f} fF)")
    ax0.plot(r.theta_deg, r.cap_B_fF, color=PALETTE["secondary"], lw=1.6,
            marker="s", ms=3, label=f"Arm B (C₀={r.cap_B0_fF:.4f} fF)")
    ax0.set_xlabel("Tilt angle [deg]")
    ax0.set_ylabel("Sense capacitance [fF]")
    ax0.set_title("C(θ) — differential sense arms")
    ax0.legend(loc="upper left")
    _annotate(ax0,
             f"Zero-angle mismatch = {r.mismatch_pct:.3f} %\n"
             f"dC/dθ|₀ (A) = {r.dCdtheta_A:.4f} fF/deg\n"
             f"dC/dθ|₀ (B) = {r.dCdtheta_B:.4f} fF/deg\n"
             f"dΔC/dθ|₀ = {r.dCdiff_dtheta:.4f} fF/deg",
             loc="lower right")

    ax1.plot(r.theta_deg, r.dCdtheta_curve_A, color=PALETTE["primary"], lw=1.6,
            label="Arm A")
    ax1.plot(r.theta_deg, r.dCdtheta_curve_B, color=PALETTE["secondary"], lw=1.6,
            label="Arm B")
    ax1.plot(r.theta_deg, r.dCdiff_dtheta_curve, color=PALETTE["fit"], lw=1.8, ls="--",
            label="Differential ΔC")
    ax1.set_xlabel("Tilt angle [deg]")
    ax1.set_ylabel("dC/dθ [fF/deg]")
    ax1.set_title("Sense sensitivity vs angle")
    ax1.legend()

    fig.suptitle(title, y=1.03, fontweight="bold")
    return fig


# =========================================================================== #
# 4. Transient ring-down with settling band
# =========================================================================== #
def plot_transient(tr, *, title: str, figsize=(10.5, 6)):
    fig, ax = plt.subplots(figsize=figsize)
    t_ms = tr.t * 1e3

    ax.plot(t_ms, tr.theta, color=PALETTE["primary"], lw=1.1, alpha=0.9,
           label="Tilt angle (step response)")
    ax.fill_between(t_ms, tr.band_lo, tr.band_hi, color=PALETTE["band"],
                   alpha=0.55, label=f"±2 % settling band ({tr.theta_ss:.3f}°)")
    ax.axhline(tr.theta_ss, color=PALETTE["secondary"], lw=1.0, ls="--", alpha=0.8)
    ax.scatter(tr.peak_times * 1e3, tr.theta_ss + np.sign(
        tr.theta[np.searchsorted(tr.t, tr.peak_times)] - tr.theta_ss) * tr.peak_amplitudes,
        color=PALETTE["accent"], edgecolor="#7A4E00", s=32, zorder=5,
        label="Detected peaks")
    ax.axvline(tr.settling_time_2pct_s * 1e3, color=PALETTE["danger"], lw=1.2,
              ls=":", label=f"t_settle(2%) = {tr.settling_time_2pct_s*1e3:.3f} ms")

    ax.set_xlabel("Time [ms]")
    ax.set_ylabel("Tilt angle [deg]")
    ax.set_title(title)
    ax.legend(loc="lower right", fontsize=8.5)
    _annotate(ax,
             f"θ_ss           = {tr.theta_ss:.3f}°\n"
             f"Overshoot      = {tr.overshoot_pct:.1f} %\n"
             f"f_damped       = {tr.damped_freq_hz/1000:.3f} kHz\n"
             f"ζ (log-decrement) = {tr.damping_ratio_zeta:.4f}\n"
             f"Q              = {tr.quality_factor_Q:.2f}\n"
             f"t_settle (2%)   = {tr.settling_time_2pct_s*1e3:.3f} ms")
    return fig


# =========================================================================== #
# 5. Tolerance sweep
# =========================================================================== #
def plot_tolerance(tol, *, title: str, tolerance_um: float = 0.5, figsize=(9, 5.5)):
    fig, ax = plt.subplots(figsize=figsize)
    ax.scatter(tol.thickness_um, tol.freq_hz, s=40, facecolor="white",
              edgecolor=PALETTE["primary"], linewidth=1.4, zorder=3,
              label="FEM sweep points")

    x_fit = np.linspace(tol.thickness_um.min(), tol.thickness_um.max(), 100)
    y_fit = tol.slope_hz_per_um * x_fit + (tol.freq_nominal_hz - tol.slope_hz_per_um * tol.thickness_nominal_um)
    ax.plot(x_fit, y_fit, color=PALETTE["fit"], lw=1.8,
           label=f"Linear fit (R²={tol.r_squared:.4f})")

    lo, hi = tol.freq_spread(tolerance_um)
    ax.axvspan(tol.thickness_nominal_um - tolerance_um,
              tol.thickness_nominal_um + tolerance_um,
              color=PALETTE["band"], alpha=0.4,
              label=f"±{tolerance_um:.1f} µm process tolerance → "
                    f"{lo/1000:.4f}–{hi/1000:.4f} kHz")
    ax.axhspan(lo, hi, color=PALETTE["band"], alpha=0.25)

    ax.set_xlabel("SOI device-layer thickness [µm]")
    ax.set_ylabel("Torsional resonance [Hz]")
    ax.set_title(title)
    ax.legend(loc="upper left", fontsize=8.8)
    _annotate(ax,
             f"Slope = {tol.slope_hz_per_um:.2f} Hz/µm\n"
             f"Sensitivity = {tol.sensitivity_pct_per_um:.3f} %/µm\n"
             f"f(nominal={tol.thickness_nominal_um:.1f} µm) = {tol.freq_nominal_hz:.1f} Hz",
             loc="lower right")
    return fig

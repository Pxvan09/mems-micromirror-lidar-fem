"""Transient/ring-down extraction with damping, Q and settling metrics."""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
from scipy.signal import find_peaks

@dataclass(frozen=True)
class TransientResult:
    t: np.ndarray
    theta: np.ndarray
    theta_ss: float
    peak_times: np.ndarray
    peak_amplitudes: np.ndarray
    log_decrement: float
    damping_ratio_zeta: float
    quality_factor_Q: float
    damped_freq_hz: float
    natural_freq_hz: float
    settling_time_2pct_s: float
    band_lo: np.ndarray
    band_hi: np.ndarray
    overshoot_pct: float


def analyze_transient(t: np.ndarray, theta: np.ndarray, *, settle_window_frac: float = 0.15,
                      band_pct: float = 2.0) -> TransientResult:
    t = np.asarray(t, dtype=float); theta = np.asarray(theta, dtype=float)
    if len(t) != len(theta) or len(t) < 20:
        raise ValueError("transient requires equal-length arrays with at least 20 samples")
    if not (np.isfinite(t).all() and np.isfinite(theta).all()):
        raise ValueError("transient contains NaN/Inf")
    if np.any(np.diff(t) <= 0):
        raise ValueError("time must be strictly increasing")
    if not (0 < settle_window_frac < 0.5) or band_pct <= 0:
        raise ValueError("invalid settling parameters")

    n = len(t); tail_n = max(10, int(n * settle_window_frac))
    theta_ss = float(np.mean(theta[-tail_n:])); resid = theta - theta_ss
    # Estimate the dominant ring frequency first; use it to reject noise peaks.
    dt = float(np.median(np.diff(t)))
    spec = np.abs(np.fft.rfft(resid - np.mean(resid)))
    freqs = np.fft.rfftfreq(n, dt)
    if len(spec) > 1:
        spec[0] = 0.0
        f_seed = float(freqs[int(np.argmax(spec))])
    else:
        f_seed = float("nan")
    # |residual| has two extrema per mechanical cycle.
    half_period_samples = max(1, int(round(0.5 / max(f_seed, 1e-12) / dt))) if np.isfinite(f_seed) else max(1, n//50)
    prominence = max(np.ptp(theta) * 0.003, np.finfo(float).eps)
    peak_idx, _ = find_peaks(np.abs(resid), distance=max(1, int(0.65*half_period_samples)), prominence=prominence)
    peak_t, peak_amp = t[peak_idx], np.abs(resid[peak_idx])
    if len(peak_amp):
        keep = peak_amp > 0.02 * peak_amp.max(); peak_t, peak_amp = peak_t[keep], peak_amp[keep]

    full_amp, full_t = peak_amp[::2], peak_t[::2]
    if len(full_amp) >= 2:
        valid = (full_amp[:-1] > 0) & (full_amp[1:] > 0)
        deltas = np.log(full_amp[:-1][valid] / full_amp[1:][valid])
        delta = float(np.median(deltas)) if len(deltas) else float("nan")
        zeta = float(delta / np.sqrt((2*np.pi)**2 + delta**2))
    else:
        delta = zeta = float("nan")
    if len(full_t) >= 2:
        periods = np.diff(full_t); f_d = float(1.0 / np.median(periods))
    else:
        f_d = float("nan")
    Q = float(1.0 / (2.0*zeta)) if np.isfinite(zeta) and zeta > 0 else float("nan")
    f_n = float(f_d / np.sqrt(1-zeta**2)) if np.isfinite(f_d) and np.isfinite(zeta) and zeta < 1 else float("nan")

    band = band_pct/100.0 * max(abs(theta_ss), np.finfo(float).eps)
    outside = np.abs(resid) > band
    t_settle = float(t[min(np.where(outside)[0][-1] + 1, n-1)]) if outside.any() else float(t[0])
    peak_exc = float(np.max(theta) - theta_ss)
    overshoot = 100.0 * max(0.0, peak_exc) / max(abs(theta_ss), np.finfo(float).eps)
    return TransientResult(t, theta, theta_ss, peak_t, peak_amp, delta, zeta, Q, f_d, f_n,
                           t_settle, np.full_like(t, theta_ss-band), np.full_like(t, theta_ss+band), overshoot)

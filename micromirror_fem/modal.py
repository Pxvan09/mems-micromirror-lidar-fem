"""Modal-spectrum post-processing with explicit drive-mode provenance."""
from __future__ import annotations
from dataclasses import dataclass
import warnings
import numpy as np
import pandas as pd

@dataclass(frozen=True)
class ModalSummary:
    table: pd.DataFrame
    drive_mode_label: str
    drive_freq_hz: float
    nearest_parasitic_label: str
    nearest_parasitic_hz: float
    separation_hz: float
    separation_ratio_pct: float
    drive_mode_identification: str


def summarize_modes(modal_table: pd.DataFrame, *, drive_mode_keyword: str = "torsional",
                    allow_lowest_mode_fallback: bool = False) -> ModalSummary:
    if len(modal_table) < 2:
        raise ValueError("modal table requires at least two modes")
    df = modal_table.copy().sort_values("freq_hz").reset_index(drop=True)
    if not np.isfinite(df["freq_hz"].astype(float)).all() or (df["freq_hz"] <= 0).any():
        raise ValueError("modal frequencies must be finite and positive")
    labels = df["label"].fillna("").astype(str)
    drive_rows = df[labels.str.lower().str.contains(drive_mode_keyword.lower(), regex=False)]
    if drive_rows.empty:
        if not allow_lowest_mode_fallback:
            raise ValueError(f"no mode label contains drive keyword '{drive_mode_keyword}'")
        warnings.warn("Drive mode label not found; using lowest-frequency mode", RuntimeWarning)
        drive_row = df.iloc[0]; identification = "fallback: lowest-frequency mode"
    else:
        drive_row = drive_rows.iloc[0]; identification = f"label keyword: {drive_mode_keyword}"
    others = df[df["mode"] != drive_row["mode"]].copy()
    others["delta_hz"] = (others["freq_hz"] - drive_row["freq_hz"]).abs()
    nearest = others.sort_values("delta_hz").iloc[0]
    sep_abs = float(abs(nearest["freq_hz"] - drive_row["freq_hz"]))
    return ModalSummary(df, str(drive_row["label"]), float(drive_row["freq_hz"]),
                        str(nearest["label"]), float(nearest["freq_hz"]), sep_abs,
                        100.0*sep_abs/float(drive_row["freq_hz"]), identification)

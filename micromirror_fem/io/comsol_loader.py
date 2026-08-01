"""Schema- and numeric-validating loaders for COMSOL 6.4 CSV exports."""
from __future__ import annotations
import pathlib
import pandas as pd
from micromirror_fem.validation import require_finite, require_unique

def _read(path):
    path = pathlib.Path(path)
    if not path.exists(): raise FileNotFoundError(path)
    return pd.read_csv(path, comment="%")

def _load(path, required, name, *, unique=None, positive=None):
    df = _read(path)
    missing=[c for c in required if c not in df.columns]
    if missing: raise ValueError(f"{name}: missing expected columns {missing}; got {list(df.columns)}")
    require_finite(df, [c for c in required if c not in {"label"}], name)
    if unique: require_unique(df, unique, name)
    if positive:
        for c in positive:
            if (df[c] <= 0).any(): raise ValueError(f"{name}: {c} must be positive")
    return df

def load_static_sweep(path): return _load(path,["voltage_V","tilt_angle_deg"],"static sweep",unique="voltage_V")
def load_modal_table(path): return _load(path,["mode","label","freq_hz"],"modal table",unique="mode",positive=["freq_hz"])
def load_capacitance_sweep(path): return _load(path,["tilt_angle_deg","cap_arm_A_fF","cap_arm_B_fF"],"capacitance sweep",unique="tilt_angle_deg",positive=["cap_arm_A_fF","cap_arm_B_fF"])
def load_transient(path): return _load(path,["time_s","tilt_angle_deg"],"transient",unique="time_s")
def load_tolerance_sweep(path): return _load(path,["thickness_um","torsional_freq_hz"],"tolerance sweep",unique="thickness_um",positive=["thickness_um","torsional_freq_hz"])

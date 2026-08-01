"""Shared validation helpers for imported COMSOL tabular data."""
from __future__ import annotations
import numpy as np
import pandas as pd

def require_finite(df: pd.DataFrame, columns: list[str], name: str) -> None:
    arr = df[columns].to_numpy(dtype=float)
    if not np.isfinite(arr).all():
        raise ValueError(f"{name}: NaN/Inf detected in {columns}")

def require_unique(df: pd.DataFrame, column: str, name: str) -> None:
    if df[column].duplicated().any():
        raise ValueError(f"{name}: duplicate {column} values")

"""
Publication-quality Matplotlib style for the micromirror FEM report figures.

Palette leans toward a photonics/LiDAR visual identity: deep indigo/teal for
device curves, warm amber for critical thresholds (pull-in, spec limits),
on a clean light background — distinct from the Bosch-BME280 repo's palette
so the two portfolio pieces don't look like copy-pasted templates.
"""
from __future__ import annotations

import pathlib
import matplotlib as mpl
import matplotlib.pyplot as plt


PALETTE = {
    "primary":    "#1B3B6F",   # deep indigo — main device curves
    "secondary":  "#0E8388",   # teal — secondary curves / arm B
    "accent":     "#EFA00B",   # amber — pull-in / threshold markers
    "danger":     "#D7263D",   # red — instability / out-of-spec
    "fit":        "#7B2D8E",   # violet — fit lines
    "muted":      "#94A3B8",   # slate grey — raw/background traces
    "band":       "#BFD7EA",   # light blue — confidence/settling bands
    "grid":       "#E2E8F0",
}


def apply_style() -> None:
    mpl.rcParams.update({
        "font.family":       "DejaVu Sans",
        "font.size":         10.5,
        "axes.titlesize":    12,
        "axes.titleweight":  "bold",
        "axes.labelsize":    11,
        "legend.fontsize":   9.5,
        "xtick.labelsize":   9.5,
        "ytick.labelsize":   9.5,
        "mathtext.fontset":  "stix",

        "figure.dpi":         110,
        "savefig.dpi":        150,
        "figure.constrained_layout.use": True,
        "savefig.bbox":       "tight",
        "savefig.pad_inches": 0.05,
        "savefig.facecolor":  "white",

        "axes.edgecolor":     "#334155",
        "axes.linewidth":     0.9,
        "axes.grid":          True,
        "grid.color":         PALETTE["grid"],
        "grid.linestyle":     ":",
        "grid.linewidth":     0.7,
        "grid.alpha":         0.9,
        "axes.axisbelow":     True,
        "axes.spines.top":    False,
        "axes.spines.right":  False,

        "xtick.direction":    "out",
        "ytick.direction":    "out",
        "xtick.minor.visible": True,
        "ytick.minor.visible": True,
        "xtick.major.size":   4.5,
        "ytick.major.size":   4.5,
        "xtick.minor.size":   2.5,
        "ytick.minor.size":   2.5,

        "legend.frameon":     True,
        "legend.framealpha":  0.94,
        "legend.edgecolor":   "#E2E8F0",
        "legend.fancybox":    True,
    })


def save_fig(fig: plt.Figure, path: str | pathlib.Path) -> pathlib.Path:
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path.with_suffix(".png"), dpi=150)
    return path.with_suffix(".png")

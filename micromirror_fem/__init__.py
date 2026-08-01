"""
micromirror_fem — post-processing & characterization toolkit for a torsional
electrostatic SOI scanning-micromirror COMSOL model.

Turns raw COMSOL Multiphysics 6.4 CSV exports (angle-voltage sweeps, modal
studies, capacitance sweeps, transient step response, thickness DoE) into
the standard set of MEMS device-characterization curves and figures used to
report a scanning micromirror design: static angle-voltage with pull-in,
modal spectrum, sense-capacitance sensitivity, ring-down / settling time,
and a fabrication-tolerance robustness study.
"""
from micromirror_fem.io.specs import load_specs

__version__ = "1.0.0"
__all__ = ["load_specs", "__version__"]

# Data provenance

This repository holds two kinds of material. They are kept separate on purpose.

## 1. The AVC micromirror (main device)

- `model/micromirror_avc_v2.mph`: my COMSOL Multiphysics 6.4 model (solid mechanics,
  electrostatics, electromechanical forces; eigenfrequency, stationary and
  time-dependent studies).
- `docs/MEMS_Micromirror_LIDAR_PavanGK.pdf`: the report with the results of that model.
- `docs/figures/avc/`: figures taken from the report.
- `data/fem_specs.yaml`, section `avc_design`: values as reported, with the mode labels
  corrected as described in the README (design review).

## 2. The Python pipeline and its validation fixtures (companion design T1)

- `data/synthetic/`: deterministic, physics-motivated **validation fixtures** generated
  by `micromirror_fem.generator` from the T1 headline values in `data/fem_specs.yaml`.
  They are **not** COMSOL solver output.
- `figures/`: plots made by the pipeline from those fixtures.
- T1 is a parallel-plate torsional mirror that I also modelled in COMSOL; that model
  file is not included here.

## Rules

- A value is described as COMSOL-derived only when it comes from a model or report in
  this repository.
- Quantities computed by the Python pipeline (pull-in estimate, mode separation,
  capacitance mismatch and sensitivity, Q, settling time, thickness sensitivity) are
  reported separately from directly exported FEM quantities.
- Real COMSOL exports go in a separate directory, using the schemas in
  `docs/comsol_export_format.md`; the same loaders and analysis functions run on them.

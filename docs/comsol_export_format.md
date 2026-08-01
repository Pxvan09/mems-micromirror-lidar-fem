# COMSOL export format

Every loader in `micromirror_fem/io/comsol_loader.py` reads a plain CSV with
an optional `%`-prefixed header comment block — exactly what COMSOL
Multiphysics 6.4 produces via **Results > Export > Table** (or **Plot >
Export > Plot Data**). Drop a real export in with the columns below and the
whole pipeline runs unchanged; the synthetic generator exists purely so the
repo is runnable without a COMSOL license or a saved `.mph` model.

## Study → CSV recipe

| Study | COMSOL export | Required columns |
|---|---|---|
| **Stationary, voltage-parametric** (`static_sweep.csv`) | Results > Derived Values > Global Evaluation, "Rigid body rotation angle" vs parametric voltage sweep, export table | `voltage_V`, `tilt_angle_deg` |
| **Eigenfrequency** (`modal_table.csv`) | Results > Derived Values > Global Evaluation of `solid.freq`, one row per mode; add a `label` column by hand after inspecting each mode shape in the 3-D plot | `mode`, `label`, `freq_hz` |
| **Stationary, voltage-parametric, electrostatics** (`capacitance_sweep.csv`) | Results > Derived Values > Global Evaluation of `ec.C11`/`ec.C22` (or `es.C_mat` terminal capacitances) for each sense electrode, vs the same angle parametrization | `tilt_angle_deg`, `cap_arm_A_fF`, `cap_arm_B_fF` |
| **Time-dependent, step excitation** (`transient_step_200V.csv`) | Results > Derived Values > Global Evaluation of rigid-body rotation angle vs time, exported at the solver's internal time steps or a fixed output rate ≥ 10× the expected ring frequency | `time_s`, `tilt_angle_deg` |
| **Stationary, thickness-parametric** (`tolerance_sweep.csv`) | Same as eigenfrequency, but re-run as a parametric sweep over device-layer thickness (edit the extrude/geometry parameter, not a material property) | `thickness_um`, `torsional_freq_hz` |

## Practical notes

* COMSOL's default CSV export uses `%` as the comment prefix for the header
  block (parameter values, unit info, solver metadata) — `pandas.read_csv(...,
  comment="%")` strips it automatically.
* Angle outputs from a rigid-body rotation probe are typically in radians;
  convert to degrees before saving (`np.degrees(...)`) so the CSV matches the
  schema above.
* For the capacitance sweep, if the model reports charge `Q` rather than
  capacitance directly, divide by the applied voitage at each parametric step
  (`C = Q / V`) before export — do this in COMSOL's post-processing rather
  than after loading, so the exported units stay self-consistent.
* Keep every export in fF (10⁻¹⁵ F) and Hz — the analysis modules assume
  these units for all threshold/sensitivity numbers reported in figures.

# MEMS Scanning Micromirror with Angular Vertical Comb Drive (LiDAR)

COMSOL Multiphysics 6.4 model, report and Python post-processing for a 1-D electrostatic
scanning micromirror on SOI: a 700 µm mirror driven by angular vertical comb (AVC) banks,
designed for beam steering in compact LiDAR.

I designed and modelled this device in the course *Advanced CMOS Devices and Technology*
(Prof. Dr. Niels Quack, IMS CHIPS / University of Stuttgart, 2026). The full write-up is
the report in [`docs/MEMS_Micromirror_LIDAR_PavanGK.pdf`](docs/MEMS_Micromirror_LIDAR_PavanGK.pdf);
the solved model is [`model/micromirror_avc_v2.mph`](model/micromirror_avc_v2.mph).

<p align="center">
  <img src="docs/figures/avc/08_rotor_assembly.png" width="620" alt="Rotor assembly of the AVC micromirror in COMSOL">
</p>

---

## Results at a glance

| Quantity | Value | Source |
|---|---|---|
| Mirror | 700 µm diameter, 20 µm SOI device layer, (100) Si with anisotropic stiffness | Model, report Table I |
| Scan mode (out-of-plane rocking about the torsion axis) | 9.0 kHz (mode 3) | Eigenfrequency study, report Fig. 3 |
| Lower in-plane translation modes | 3.37 and 3.94 kHz | Eigenfrequency study |
| Static mechanical tilt | 1.0° at 100 V, 3.0° at 180 V, 3.6° at 200 V (optical deflection = 2× mechanical) | Stationary voltage sweep |
| Step response (160 V) | Rings at 8.97 kHz, decay 0.73 per cycle → ζ ≈ 0.05, τ ≈ 355 µs, 2 % settling ≈ 1.4 ms, steady state 2.4° | Time-dependent study |
| Readout capacitance of the comb bank | Rises from about 0.74 pF to 0.87 pF between 15 V and 120 V | Stationary sweep, report Fig. 6 |
| Design target | ≥ 2° mechanical tilt: met with 20 % margin at 160 V | Report |

Damping check: a constant decay ratio r = 0.73 per cycle gives δ = ln(1/r) ≈ 0.315 and
ζ = δ / 2π ≈ 0.05; with ωₙ ≈ 2π · 8.97 kHz, τ = 1/(ζωₙ) ≈ 355 µs and 4τ ≈ 1.4 ms.

---

## The device

<p align="center">
  <img src="docs/figures/avc/01_layout_schematic.png" width="420" alt="Layout: mirror, shuttles, movable and fixed comb banks, flexures">
</p>

A circular mirror sits between two shuttles that carry the movable comb fingers. Long
flexures along the torsion axis suspend the rotor; fixed comb banks are anchored to the
substrate. A voltage between movable and fixed fingers produces a torque that rotates
the mirror until it balances the restoring torque of the flexures. Decoupling the mirror
from the actuator means no electrode sits under the mirror, so the tilt is not limited by
a parallel-plate gap.

| Parameter | Value |
|---|---|
| Mirror diameter | 700 µm |
| Device-layer (structure) thickness | 20 µm |
| Flexure width | 17 µm |
| Comb finger width | 6 µm |
| Flexure length | 1200 µm on each side |
| Comb fingers | Two movable banks of 40 fingers and two fixed banks of 38 fingers, 170 µm long |
| Angular offset | The movable part (mirror and movable comb banks) is pre-tilted by 3° against the fixed banks in the model geometry, the offset an AVC needs to produce torque at rest |

### What the model contains

`model/micromirror_avc_v2.mph` (COMSOL 6.4):

- **Physics:** Solid Mechanics, Electrostatics and the Electromechanical Forces
  coupling.
- **Material:** single-crystal silicon with the anisotropic (100) stiffness matrix.
- **Studies:** eigenfrequency, stationary voltage sweep and time-dependent step
  response.

---

## Simulation results

**Modal spectrum.** The scan mode is the out-of-plane rocking mode at about 9.0 kHz,
which is also the frequency the transient rings at. Two in-plane translation modes lie
below it (3.37 and 3.94 kHz), and the next out-of-plane modes are at 10.5 kHz (piston)
and 13.0 kHz (rocking II).

<p align="center">
  <img src="docs/figures/avc/02_modal_spectrum.png" width="640" alt="First six eigenmodes">
</p>

**Static tilt and stress.** The tilt grows roughly with V², as expected for electrostatic
torque against a linear spring.

<p align="center">
  <img src="docs/figures/avc/04_static_tilt_vs_voltage.png" width="420" alt="Static tilt versus voltage">
  <img src="docs/figures/avc/03_von_mises_stress.png" width="420" alt="Von Mises stress">
</p>

**Step response at 160 V.** A lightly damped second-order response.

<p align="center">
  <img src="docs/figures/avc/06_transient_step_160V.png" width="520" alt="Transient tilt for a 160 V step">
</p>

---

## Proposed fabrication flow

<p align="center">
  <img src="docs/figures/avc/07_process_flow.png" width="760" alt="Proposed SOI process flow">
</p>

SOI wafer (20 µm device layer, 2 µm buried oxide, 300 µm handle): backside cavity by
Bosch DRIE with an oxide hard mask (M1), mirror metal by evaporation and lift-off (M2),
structural DRIE of the device layer down to the buried oxide (M3), vapor-phase HF
release, optional anti-stiction monolayer, dicing and packaging. Details and reasoning
are in section III of the report.

---

## Design review and next steps (November 2026)

Reviewing the report after submission, I found the following points. They do not change
the model, but they change how I would describe and build the device.

1. **Mode identification.** The report text calls the 3.4–3.9 kHz pair the operating
   modes. The mode-shape plots and the 8.97 kHz ring in the transient show that the scan
   mode is the rocking mode near 9.0 kHz, with the two in-plane modes below it. This
   README uses the corrected labels. Next: check the in-plane modes against shock and
   drive harmonics.
2. **Mirror metal versus vapor-HF release.** The report proposes Ti/Au (10/100 nm).
   HF etches titanium, so the adhesion layer would be attacked during release and the
   gold could delaminate. A chromium adhesion layer, protecting the metal, or depositing
   the metal after release are the alternatives to evaluate.
3. **Angular offset in fabrication.** The model includes the 3° pre-tilt that an AVC
   needs, but the single structural DRIE in the proposed flow produces movable and
   fixed fingers in one plane. A dedicated step to create the offset is still missing
   from the flow.
4. **Rotor mass.** The reported rotor mass (1.49 × 10⁻¹¹ kg) is far below a hand
   estimate for the silicon disk alone (π · (350 µm)² · 20 µm · 2329 kg/m³ ≈ 1.8 × 10⁻⁸ kg),
   so the extraction (unit or domain selection) is wrong; the value will be
   re-extracted from the model. The torsional stiffness (2.51 × 10⁻⁶ N·m/rad per
   flexure) and the 9.0 kHz scan mode imply a rotor moment of inertia of about
   1.6 × 10⁻¹⁵ kg·m², which is plausible for the mirror plus shuttles and combs.
5. **Angles.** The plotted tilt is the mechanical angle; the optical scan angle of the
   reflected beam is twice that.
6. **Backside hard-mask budget.** The flow uses about 1 µm of oxide as the hard mask
   for the 300 µm backside etch and quotes a selectivity above 100:1. At 100:1, 1 µm
   of oxide only lasts for about 100 µm of silicon, so the etch needs either a
   selectivity well above 300:1 or a thicker mask (several µm of oxide, or oxide plus
   thick resist).
7. **Release window.** Vapor HF must undercut more than 8.5 µm to free the 17 µm wide
   flexures if they sit on the buried oxide, while the 20 µm × 20 µm anchors would
   fail at a 10 µm undercut. That margin is too small; larger anchors, release holes,
   or flexures placed over the backside cavity would widen it.

---

## Python post-processing pipeline

`micromirror_fem/` turns COMSOL table exports into the numbers a MEMS designer needs:
pull-in voltage from a fitted torque-balance model, modal separation, capacitance
mismatch and sensitivity, log-decrement damping and settling time, and the frequency
sensitivity to device-layer thickness.

| Module | What it extracts |
|---|---|
| `static.py` | Angle–voltage fit and pull-in estimate (parallel-plate reduced-order model) |
| `modal.py` | Mode table, drive-mode identification, separation to the nearest parasitic mode |
| `capacitance.py` | C(θ) for two sense arms, dC/dθ, zero-angle mismatch |
| `transient.py` | Peak detection, logarithmic decrement, damped frequency, 2 % settling time |
| `tolerance.py` | Resonance versus SOI thickness, %/µm sensitivity |

**How it was developed and tested.** I built and tested the pipeline on a simpler
companion design, **T1**: a parallel-plate torsional mirror (electrodes under the
mirror), which I also modelled in COMSOL. Parallel-plate actuation has a closed-form
pull-in solution (θ = θ_max/3), which makes it a good known-answer test. The CSVs in
`data/synthetic/` are deterministic fixtures generated from T1's headline values
(torsional mode 2462.5 Hz, 2.22° at 200 V); they are **not COMSOL solver exports**, and
the five plots in `figures/` are made from them. The T1 `.mph` file is not part of this
repository. See [`docs/DATA_PROVENANCE.md`](docs/DATA_PROVENANCE.md).

**Status.** The pipeline runs and is covered by known-answer tests. Running it on table
exports from the AVC model (`docs/comsol_export_format.md` lists the exact exports) is
the next step; the static module will need a comb-drive torque model instead of the
parallel-plate one.

```bash
git clone https://github.com/Pxvan09/mems-micromirror-lidar-fem.git
cd mems-micromirror-lidar-fem
python -m pip install -e .[dev]
mirror-generate   # writes the T1 validation fixtures to data/synthetic/
mirror-run        # analysis and figures
python -m pytest -q
```

---

## Repository structure

```
mems-micromirror-lidar-fem/
├── model/micromirror_avc_v2.mph      # COMSOL 6.4 model of the AVC micromirror
├── docs/
│   ├── MEMS_Micromirror_LIDAR_PavanGK.pdf   # report
│   ├── figures/avc/                  # figures from the report
│   ├── DATA_PROVENANCE.md
│   └── comsol_export_format.md       # which tables to export from COMSOL
├── micromirror_fem/                  # Python post-processing package
├── data/
│   ├── fem_specs.yaml                # reference values: AVC design and T1
│   └── synthetic/                    # T1 validation fixtures
├── figures/                          # pipeline output (T1 fixtures)
├── notebooks/                        # walkthrough of the pipeline
├── scripts/  tests/
└── .github/workflows/ci.yml          # tests on Python 3.10–3.13
```

---

## References

1. P. R. Patterson et al., "A scanning micromirror with angular comb drive actuation,"
   *Proc. IEEE MEMS*, 2002.
2. D. Hah et al., "Theory and experiments of angular vertical comb-drive actuators for
   scanning micromirrors," *IEEE J. Sel. Topics Quantum Electron.*, 10(3), 2004.
3. U. Krishnamoorthy, D. Lee and O. Solgaard, "Self-aligned vertical electrostatic
   combdrives for micromirror actuation," *J. Microelectromech. Syst.*, 12(4), 2003.
4. M. A. Hopcroft, W. D. Nix and T. W. Kenny, "What is the Young's modulus of silicon?,"
   *J. Microelectromech. Syst.*, 19(2), 2010.

---

## Author

**Pavan G. Kulkarni**, M.Sc. Electrical Engineering (Nano and Opto Electronics),
University of Stuttgart. [github.com/Pxvan09](https://github.com/Pxvan09)

## License

MIT for the code (see [`LICENSE`](LICENSE)). The report and the COMSOL model are shared
for reference.

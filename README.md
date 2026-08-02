# MEMS Micromirror FEM — Post-Processing & Characterization Toolkit

> Python post-processing pipeline for a COMSOL Multiphysics electromechanics model of a
> torsional electrostatic SOI scanning micromirror — turning raw FEM exports into the
> standard MEMS device-characterization curves: static angle-voltage with pull-in, modal
> spectrum, differential sense capacitance, transient ring-down, and a fabrication-tolerance
> robustness sweep.

![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)
![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)
![Tests](https://img.shields.io/badge/tests-10%2B%20passing-brightgreen.svg)
![COMSOL](https://img.shields.io/badge/COMSOL-6.4%20Electromechanics-orange.svg)

---

## Why this repo exists

This is the analysis layer for **design T1**, a parallel-plate torsional electrostatic
scanning micromirror on SOI, modeled in COMSOL Multiphysics 6.4 (Electromechanics
interface, moving mesh, anisotropic (100) Si stiffness tensor). COMSOL gets you a `.mph`
file and a handful of exported CSVs; it does not get you the report-ready figures a MEMS
designer actually needs — pull-in voltage extracted from a fitted torque-balance model,
modal separation ratios, sense-capacitance mismatch, log-decrement damping, a fabrication-
tolerance sensitivity number. That translation from raw sweep data to engineering
decision-numbers is what this repo automates.

It's built to run standalone: a physics-based synthetic generator produces CSVs in the
exact schema a real COMSOL export would have (see
[`docs/comsol_export_format.md`](docs/comsol_export_format.md)), calibrated to the
representative simulation numbers below. Drop in a real export with the same columns and
every module runs unchanged on measured data.

> **Two designs, both mine.** My primary scanning-micromirror design uses an
> **angular vertical comb (AVC)** drive and is documented in my own report,
> *"MEMS Scanning Micromirror with Angular Vertical Comb-Drive Actuation"*
> (COMSOL FEM: modes 3.4–3.9 kHz, 3.6° optical tilt near 200 V, 8.97 kHz damped
> ring, ~1.4 ms settling). **Design T1 in this repo is a companion
> parallel-plate torsional study** I built to develop and validate this analysis
> pipeline against the classic one-third-gap pull-in model. The comb-drive
> figures in `data/fem_specs.yaml` are my own AVC design, kept as the
> architectural comparison point (comb drives trade a more complex fabrication
> flow for the larger stable tilt a parallel-plate design gives up to pull-in).

---

## The 30-second tour

```bash
git clone https://github.com/Pxvan09/mems-micromirror-lidar-fem.git
cd mems-micromirror-lidar-fem
python -m pip install -e .[dev]
mirror-generate   # deterministic validation fixtures → data/synthetic/
mirror-run        # analysis + figures
python -m pytest -q
```

Or open [`notebooks/01_micromirror_fem_walkthrough.ipynb`](notebooks/01_micromirror_fem_walkthrough.ipynb)
for the full narrative walkthrough with inline figures.

---

## Design T1 — representative simulation numbers

| Parameter | Value |
|---|---|
| Actuator | Parallel-plate torsional (electrode pair under mirror) |
| Platform | SOI, (100) Si, anisotropic stiffness tensor |
| Torsional drive mode | **2462.5 Hz** |
| Nearest parasitic mode | Piston (out-of-plane), ~116 % of drive frequency away |
| Static tilt @ 200 V | **2.22°** (quadratic electrostatic torque balance) |
| Pull-in voltage | **~213 V ROM estimate** (200 V operating point ≈ 96 % of pull-in — a ~3.6 % margin) |
| Sense capacitance mismatch | **0.23 %** between differential arms (7.4143 fF / 7.4313 fF) |
| Damped ring frequency | ~2.44 kHz |
| 2 % settling time | ~2.1 ms |
| SOI thickness sensitivity | ~0.37 %/µm (18→22 µm shifts 2444.0→2479.8 Hz) |

The table above contains **reference anchors for the T1 analysis workflow**. The repository currently ships deterministic synthetic validation fixtures so the complete pipeline is runnable without the proprietary/raw COMSOL model. These fixtures are **not claimed to be solver exports**. When real COMSOL tables are supplied using the documented schema, the same post-processing modules operate on them unchanged. See `docs/DATA_PROVENANCE.md`.

---

## What each module does

| Module | What it extracts | Why it matters |
|---|---|---|
| `static.py` | Fits $V^2 = K\theta(1-\theta/\theta_{max})^2$ to the angle-voltage sweep; reports pull-in voltage, pull-in angle, and operating margin | Parallel-plate actuators are pull-in limited — this tells you how close to the cliff edge the design operates at its rated drive voltage |
| `modal.py` | Tabulates the 6-mode eigenfrequency spectrum, identifies the drive mode and nearest parasitic, computes separation | Small mode separation risks cross-coupling from drive-signal harmonics or mechanical shock |
| `capacitance.py` | C(θ) for both differential sense arms, dC/dθ sensitivity, zero-angle mismatch | Sets the charge-amp gain requirement and the mismatch a chopped/CDS readout needs to null |
| `transient.py` | Peak detection, logarithmic-decrement damping ratio, damped ring frequency, 2 % settling time | Bounds the achievable frame rate in quasi-static (step-and-settle) addressing |
| `tolerance.py` | Linear fit of resonance vs SOI device-layer thickness, %/µm sensitivity, tolerance-to-frequency-band propagation | Tells a process engineer whether the as-fabricated thickness spread needs per-die trimming |

---

## Physics — why a parallel-plate torsional actuator pulls in

The electrostatic torque on a tilted parallel-plate electrode scales with the square of
applied voltage and with $dC/d\theta$, which itself grows as the local gap shrinks with
tilt. Modeling the gap as $g(\theta) \approx g_0(1-\theta/\theta_{max})$ and balancing
against a linear mechanical restoring torque $T_m = k\theta$ gives:

$$
V^2 = K \cdot \theta \cdot \left(1 - \frac{\theta}{\theta_{max}}\right)^2
$$

This has a maximum at $\theta_{pull\text{-}in} = \theta_{max}/3$ — the classic one-third-gap result for the idealized lumped parallel-plate model. A finite torsional micromirror with fringing fields and distributed electrostatic torque need not follow this reduced-order model exactly; the fitted pull-in value is therefore reported as a **ROM estimate**, to be compared with nonlinear COMSOL stability/sweep results when those exports are available.
`static.py` fits this closed form directly to the swept data (rather than reading off the
maximum voltage point, which is noisy) to get a much more robust pull-in estimate.

This is also the direct engineering trade-off against comb-drive actuation: comb fingers
keep constant overlap area as they rotate, so they don't suffer this transverse
instability and can reach a larger stable tilt — at the cost of a more complex,
multi-mask, self-aligned fabrication process. `data/fem_specs.yaml` keeps a labeled
external reference point for this comparison.

---

## Repository structure

```
mems-micromirror-fem/
├── micromirror_fem/
│   ├── static.py            # angle-voltage fit, pull-in extraction
│   ├── modal.py              # eigenmode tabulation, separation, drive-mode ID
│   ├── capacitance.py        # C(θ), dC/dθ, differential mismatch
│   ├── transient.py          # ring-down peak detection, log-decrement, settling time
│   ├── tolerance.py          # thickness-DoE robustness sweep
│   ├── generator.py          # physics-based synthetic COMSOL-export generator
│   ├── io/                   # spec loader + COMSOL CSV schema validation
│   └── viz/                  # publication-style plots
├── data/
│   ├── fem_specs.yaml         # single source of truth — all anchor numbers
│   └── synthetic/             # 5 CSVs, regenerable
├── scripts/
│   ├── generate_synthetic_exports.py
│   └── run_full_analysis.py
├── notebooks/01_micromirror_fem_walkthrough.ipynb
├── figures/                    # 5 auto-generated PNGs
├── tests/                       # 5 pytest known-answer tests
└── docs/comsol_export_format.md # exact COMSOL export recipe per study
```

---

## Reproducibility

* All RNGs are seeded.
* Every synthetic CSV has a documented column schema in
  [`docs/comsol_export_format.md`](docs/comsol_export_format.md) — matching a real COMSOL
  6.4 `Export > Table` output exactly.
* 10+ pytest known-answer and failure-mode tests validate the numerical core against exact analytic solutions
  (e.g. constructing an angle-voltage sweep from the closed-form model with known K and
  θ_max, and verifying the fitter recovers them within 2%).

```bash
pytest tests/ -v
```

---

## Related work

* [`bosch-bme280-characterization`](https://github.com/Pxvan09/bosch-bme280-characterization)
  — a companion metrology/characterization toolkit (GUM uncertainty, Gauge R&R, Cpk, Allan
  deviation) built for the Bosch BME280 environmental sensor, applying the same
  characterize-from-raw-data philosophy to a different sensing modality.
* [`nrf9160-pharma-cold-chain-monitor`](https://github.com/Pxvan09/nrf9160-pharma-cold-chain-monitor)
  — real hardware BME280 I²C integration on an Altium-designed PCB, validated on the bench.

---

## Author

**Pavan G. Kulkarni** — M.Sc. Electrical Engineering, *Nano & Opto Electronics*,
Universität Stuttgart. MEMS design and finite-element modeling in COMSOL Multiphysics,
analog CMOS design (Cadence Virtuoso), sensor characterization background from MPA
Stuttgart.

* GitHub: [github.com/Pxvan09](https://github.com/Pxvan09)

---

## License

MIT — see [`LICENSE`](LICENSE).

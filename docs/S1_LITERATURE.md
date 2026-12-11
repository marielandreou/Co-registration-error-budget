# S1 · Literature and positioning

Status: draft for Mariel's review (session 2, 2026-12-11).
Every value below was read from the paper's full text (PubMed Central or the publisher's open-access copy)
unless it is marked otherwise. Values are given as stated in the source, with the table or section they
come from. Anything without a verified source is marked **[UNVERIFIED]** and is not used as a fixed
parameter; where possible we measure it from the real recording instead.

## 1. Anchor papers: verification

All six DOIs resolve to the expected papers (checked against OpenAlex, 2026-12-11).

| # | Reference | DOI | Checked |
|---|---|---|---|
| A1 | Zetter R, Iivanainen J, Stenroos M, Parkkonen L (2018). Requirements for coregistration accuracy in on-scalp MEG. *Brain Topogr* 31(6):931-948 | [10.1007/s10548-018-0656-5](https://doi.org/10.1007/s10548-018-0656-5) | full text (PMC6182446) |
| A2 | Iivanainen J, Stenroos M, Parkkonen L (2017). Measuring MEG closer to the brain: performance of on-scalp sensor arrays. *NeuroImage* 147:542-553 | [10.1016/j.neuroimage.2016.12.048](https://doi.org/10.1016/j.neuroimage.2016.12.048) | full text (PMC5432137) |
| A3 | Zetter R, Iivanainen J, Parkkonen L (2019). Optical co-registration of MRI and on-scalp MEG. *Sci Rep* 9:5490 | [10.1038/s41598-019-41763-4](https://doi.org/10.1038/s41598-019-41763-4) | full text (PMC6445124) |
| A4 | **Cao F, An N, Xu W, Wang W, Yang Y, et al.** (2021). Co-registration comparison of on-scalp magnetoencephalography and magnetic resonance imaging. *Front Neurosci* 15:706785 (authors confirmed: first author Fuzhi Cao, Beihang University; 8 authors) | [10.3389/fnins.2021.706785](https://doi.org/10.3389/fnins.2021.706785) | full text (PMC8414551) |
| A5 | Tierney TM, Alexander N, Mellor S, Holmes N, Seymour RA, O'Neill GC, Maguire EA, Barnes GR (2021). Modelling optically pumped magnetometer interference in MEG as a spatially homogeneous magnetic field. *NeuroImage* 244:118484 | [10.1016/j.neuroimage.2021.118484](https://doi.org/10.1016/j.neuroimage.2021.118484) | abstract (OpenAlex) + UCL repository copy, read via a summarising fetch (see note) |
| A6 | Seymour RA, Alexander N, Mellor S, O'Neill GC, Tierney TM, Barnes GR, Maguire EA (2022). Interference suppression techniques for OPM-based MEG: opportunities and challenges. *NeuroImage* 247:118834 | [10.1016/j.neuroimage.2021.118834](https://doi.org/10.1016/j.neuroimage.2021.118834) | full text (PMC8803550) |

Note on A5: the full text is not in PMC, and the sandbox cannot download the PDF. Its numbers below come
from a fetch tool that summarised the UCL repository PDF. Mariel should spot-check them (Section 4.1,
Fig. 1 caption, Section 3.3) before we cite them in the report.

Additional verified papers that matter for positioning (all DOIs checked in OpenAlex; full text read
unless noted):

| # | Reference | DOI | Why it matters |
|---|---|---|---|
| B1 | Hill RM et al. (2020). Multi-channel whole-head OPM-MEG: helmet design and a comparison with a conventional system. *NeuroImage* 219:116995 | [10.1016/j.neuroimage.2020.116995](https://doi.org/10.1016/j.neuroimage.2020.116995) | measured rigid-helmet vs flexible-cap co-registration errors; beamformer simulation of systematic vs random errors (overlaps with our H2) |
| B2 | Borna A et al. (2022). Cross-axis projection error in optically pumped magnetometers and its implication for MEG systems. *NeuroImage* 247:118818 | [10.1016/j.neuroimage.2021.118818](https://doi.org/10.1016/j.neuroimage.2021.118818) | a *physical* source of sensor-wise orientation error: a remnant field rotates the sensitive axis |
| B3 | Hill RM et al. (2025). Determining sensor geometry and gain in a wearable MEG system. *Imaging Neurosci* 3 | [10.1162/imag_a_00535](https://doi.org/10.1162/imag_a_00535) | measured sensor position/orientation errors vs CAD; sensitive axis vs casing |
| B4 | Pang M, Huang Z, Ding Z, Han B (2022). Co-registration error analysis and array calibration for OPM-MEG system. *IEEE Trans Instrum Meas* 71:1-12 | [10.1109/tim.2022.3216411](https://doi.org/10.1109/tim.2022.3216411) | analyses error sources of the co-registration chain (closest prior work to our "budget" idea); **abstract only** (closed access) |
| B5 | Tierney TM et al. (2022). Spherical harmonic based noise rejection and neuronal sampling with multi-axis OPMs. *NeuroImage* 258:119338 | [10.1016/j.neuroimage.2022.119338](https://doi.org/10.1016/j.neuroimage.2022.119338) | basis of `compute_proj_hfc(order>=2)` in MNE; **not read yet** |
| B6 | Duque-Muñoz L et al. (2019). Data-driven model optimization for optically pumped magnetometer sensor arrays. *Hum Brain Mapp* 40:4357-4369 | [10.1002/hbm.24707](https://doi.org/10.1002/hbm.24707) | UCL group: perturbs sensor geometry in simulation and recovers the true geometry from OPM data by Bayesian model comparison (scanner-casts); **abstract only so far** |

## 2. What Zetter et al. 2018 found (A1), so that we claim only what is new

**Setup.** Ten adult subjects (FreeSurfer anatomy, 3-shell linear Galerkin BEM). A *hypothetical*
184-sensor whole-head OPM array, built on a sphere and projected onto each scalp: 20 x 20 mm footprint,
sensitive volume a 3 mm cube (8 integration points), its closest edge 4.5 mm from the scalp, measuring
the field component normal to the scalp (single axis). A sparser 102-sensor OPM array was also tested.
The baseline was a 306-channel Elekta Neuromag SQUID array (102 magnetometers + 204 planar gradiometers)
**without any co-registration error**. Noise: OPM 15 fT/√Hz (also 3 fT/√Hz in one dipole scenario),
SQUID 3 fT/√Hz and 3 fT/(cm·√Hz). No interference, no brain noise.

**Error model.** *Only sensor-wise random errors*, independent per sensor:
position drawn uniformly in a sphere (RMS 2, 4, 6 mm), orientation tilted in a random direction
(RMS 5°, 10°, 15°), and the combinations 2 mm + 5°, 4 mm + 10°, 6 mm + 15°. 50 erroneous arrays per
subject and level (500 per scenario). No rigid (whole-array) errors, no separate depth (normal) vs
tangential errors.

**Methods and metrics.** MNE (fixed orientation; PPE and spatial dispersion), dipole fit, and LCMV
beamformer; separate source spaces for simulation and fit for dipoles and LCMV (to avoid the inverse
crime), but not for MNE. Forward metrics: relative error (RE) and correlation (CC) of topographies.
Shallow vs deep split at 30 mm from the inner skull.

**Findings** (Discussion, "Requirements for Sensor Localisation Accuracy"):
- Superficial sources are affected more than deep ones.
- Position error matters more than orientation error. Orientation error mainly changes topography
  *amplitude* (RE) rather than *shape* (CC).
- For shallow sources, 4 mm RMS position error raised localisation error by 7% (MNE), 10% (dipole,
  3 fT/√Hz OPM noise) and 8% (LCMV). 2 mm + 5° gave < 6% for every method; 4 mm + 10° gave 17%,
  11% and 10% (MNE, dipole, LCMV).
- At 15 fT/√Hz the dipole fit was less sensitive, because noise masked the geometry error.
- **Guideline: 4 mm RMS position and 10° RMS orientation error.** Below that, the OPM array performed
  at or above the error-free SQUID array; above it, "the advantage of on-scalp MEG may be lost".
- The authors themselves flag that SSS-type interference suppression "may also have stricter
  coregistration requirements" (citing Nurminen et al. 2008), but they did not test it.

**What is therefore NOT new here:** that position > orientation for localisation (H1) and that
superficial sources suffer most. This is a **replication** on a real array, not a discovery.

## 3. Positioning: what is new in this project

1. **A real array.** Zetter et al. used a hypothetical dense single-axis array. We use the real
   UCL/FIL array of `ucl_opm_auditory` (sub-002). The real sensor count, axes and coverage are
   checked in S2. Note that Seymour et al. (A6) describe the *moving* auditory experiment with 43
   dual-axis QZFM Gen-2 sensors (86 channels) in a subject-specific 3D-printed "scanner-cast". The
   MNE dataset is the *stationary* recording (`auditory_OPM_stationary.zip`), and its MNE docs cite
   Seymour et al. 2022. Its exact geometry is checked from the data in S2, not assumed.
2. **Rigid vs sensor-wise errors, and a budget.** A1 had no rigid errors. Hill et al. 2020 (B1, Appendix 1)
   simulated a beamformer with "systematic" (same for all sensors) vs "random" errors. They found that
   localisation error was marginally worse for the rigid case, but the source time course was more
   faithful. Pang et al. 2022 (B4) analysed the error sources of the co-registration chain
   analytically and experimentally. Duque-Muñoz et al. 2019 (B6) perturbed the geometry of UCL
   scanner-cast arrays and used the width of model-evidence "perturbation curves" to compare
   systems: that is close in spirit, but it measures model evidence, not localisation bias or scatter.
   As far as we found, **no study splits the localisation error into
   bias (rigid) and scatter (sensor-wise) for dipole fit and dSPM, or tests whether components add
   in quadrature (H3).** That is our main methodological claim. B4 must be read in full before we
   make it in the report (it is closed access; Mariel may have library access).
3. **HFC × orientation error (H4).** HFC "does not require knowledge of the underlying neuroanatomy
   nor the sensor positions. It only needs information about the sensor orientation" (A5, abstract).
   A5's discussion names accurate knowledge of the sensitive axis, cross-talk and gain as open issues,
   but gives no quantitative effect. A search on 2026-12-11 (OpenAlex full-text query "homogeneous
   field correction" × orientation/calibration/gain error) found **no study that quantifies residual
   interference after HFC as a function of orientation error**. That is our new, testable claim.
   A search is not proof of absence, so the report will say "to our knowledge".
4. **Real-data check** on the recorded M100 (S7). A1 was simulation-only.

## 4. Parameter table (values with sources)

### 4.1 Measured co-registration errors (anchor the sweep ranges)

| Component | Value(s) | Context | Source |
|---|---|---|---|
| Rigid translation | 0.76 / 0.86 / 1.52 mm | phantom, final error: laser scanner / Polhemus / structured-light | A4, Table 3 |
| Rigid translation | 3.12 / 1.30 mm | human, Polhemus / structured-light vs laser-scanner reference | A4, Table 6 |
| Rigid rotation | 0.23° / 0.37° / 1.10° | phantom: laser / Polhemus / structured-light | A4, Table 3 |
| Rigid rotation | 1.39° / 1.32° | human: Polhemus / structured-light | A4, Table 6 |
| Sensor location (after co-reg) | 0.72 ± 0.19 / 1.22 ± 0.30 / 2.19 ± 1.02 mm | phantom: laser / Polhemus / structured-light (includes the rigid part) | A4, Table 3 |
| Sensor location (after co-reg) | 3.47 ± 1.41 / 1.96 ± 0.73 mm | human: Polhemus / structured-light | A4, Table 6 |
| Sensor location, rigid helmet | 3.9 mm average (across sensors) | Nottingham rigid helmet | B1 |
| Sensor location, flexible cap | 2.6 mm average, 3.6 mm max | Nottingham flexible cap | B1 |
| Sensor location vs CAD | 2.9 mm (HALO) / 3.4 mm (matrix coil) | mean absolute distance, one run | B3 |
| Sensor location (calibration) | 2.5 mm | coil calibration within 250 mm | B4 (abstract) |
| Polhemus-based co-registration | "3 to 7 mm" | as summarised by A3 from four earlier studies (secondary) | A3, Discussion |
| Optical scanner reproducibility | 0.87 mm mean surface error | phantom head, 5 scans | A3, Results |
| Phantom dipole localisation | 2.14 ± 1.07 mm | 9-OPM system + optical co-registration | A3, Results |
| Sensor orientation (after co-reg) | 0.18° / 0.27° / 0.91° | phantom: laser / Polhemus / structured-light | A4, Table 3 |
| Sensor orientation (after co-reg) | 1.12° / 1.06° | human: Polhemus / structured-light | A4, Table 6 |
| Sensor orientation, helmets | 0.94° (rigid), 1° (flexible) | average across sensors | B1 |
| Sensitive axis vs calibration | 1.0-1.6° mean, up to 7.6° | agreement between two calibration methods (HALO vs MC) per axis | B3 |
| Sensitive axis (calibration) | 2° | coil calibration | B4 (abstract) |
| CAPE axis rotation | 2.86°/nT measured (3.33°/nT simulated) | rotation of the sensitive axis by a static field along the laser axis | B2, Sec. 4.2 / Fig. 8 |
| Sensor depth (normal) error | **no measured value found** | depth is measured by hand in A3; A4 says a vernier caliper reaches ≤ 0.1 mm but did not measure depth | gap, [UNVERIFIED] |

**Reading.** Rigid errors in practice: about 1-3 mm and about 0.2-1.4°. Sensor-wise position errors:
about 1-4 mm. Orientation errors: about 1-2° from co-registration. CAPE adds roughly 3° per nT of
remnant field along the laser axis (B2), and B2 recommends keeping the remnant field below ±1 nT.
Our sweeps (0-10 mm, 0-5°, 0-15°) cover all of these with margin. The measured values will be drawn
as reference lines on the budget figure.

### 4.2 SQUID-like baseline

| Parameter | Value | Source |
|---|---|---|
| SQUID sensor-scalp distance | "typically about 2 cm" (lower limit set by thermal isolation) | A2, Introduction |
| | "at least 2 cm away from the scalp in most commercial systems" | A3, Introduction |
| | "approximately 2 cm" | A4, Introduction |
| **Chosen:** `squid_like_scalp_distance_mm` | **20 mm** (cited minimum, so it is conservative for the OPM advantage) | A2, A3, A4 |
| Sensitivity check | 30 mm | design choice, **not cited** |
| SQUID noise (Elekta, typical) | 3 fT/√Hz magnetometer, 3 fT/(cm·√Hz) gradiometer | A1, A2 |
| OPM noise (QuSpin, used in A1) | 15 fT/√Hz | A1 |

### 4.3 Noise, signal, interference

| Parameter | Value | Source / plan |
|---|---|---|
| OPM sensor noise | from the real recording's baseline covariance | S2 (data); A1's 15 fT/√Hz for comparison only |
| M100 dipole moment | **[UNVERIFIED]**: not taken from literature; estimated from a dipole fit to the real M100 | S2/S7 (data) |
| SNR | from the real M100 / baseline | S2 (data) |
| Remnant field in 2-3 layer MSR | "a few 10's of nT" | A6, Sec. 2 |
| Remnant after dynamic nulling | ~0.5 nT (citing Holmes 2019; Iivanainen 2019) and 0.29 nT (citing Rea 2021) | A6, Sec. 2 (secondary) |
| Low-frequency interference, raw | 10²-10³ pT change per 1 s chunk (moving participant); 7-70 pT (stationary finger-tapping) | A6, Figs. 8A and 17A |
| Interference, empty room | "few hundred picotesla" uncorrected, "tens of picotesla" after correction | A5, Fig. 1 caption |
| HFC suppression | ≈20 dB (drift < 1 Hz and 50 Hz), up to 15 dB (3-20 Hz) in empty room; sensor-level SNR × 3 in the auditory experiment | A5, Sec. 4.1 and abstract |
| Uniform interference amplitude for H4 | **estimated from this dataset** (HFC fit of the homogeneous field), with A5/A6 as plausibility range | S6 |
| Interference gradient (pT/cm) | **[UNVERIFIED]**: no verified literature value found; estimate from the data with `compute_proj_hfc(order=2)` | S6 |

### 4.4 Design values taken from A1 for comparability

| Parameter | Value | Source |
|---|---|---|
| Shallow/deep split | 30 mm from the inner skull | A1, "Metrics and Computation" |
| Reject perturbed sensors inside/too close to the scalp | integration points < 2 mm from the scalp | A1, "Sensor Arrays" |
| Repetitions per level | 50 per subject × 10 subjects in A1; we have one subject, so N is set by the CI in S5 | A1 |

## 5. Consequences for the design (proposals for Mariel)

1. **H4 is grounded and new.** Since HFC uses only orientations (order 1), residual ≈ (N_true − N_model) · b
   for a homogeneous field b. For small tilts the residual per sensor scales as |b| · sin θ ≈ |b| · θ.
   For example (pure arithmetic, not a result), b = 100 pT and θ = 2° (0.035 rad) give about 3.5 pT,
   which is on the order of an evoked response. So the interesting orientation range for H4 is likely
   **0-5°**, much lower than the 10° localisation guideline of A1. We will test this, not assume it.
2. With `order=2` (gradients), HFC also depends on sensor *positions*, so position errors leak too.
   We propose order 1 as the main H4 analysis and order 2 as a secondary one.
3. **Orientation errors have two physical sources**: geometric (slot or casing, ≈1-2°, A4/B1/B3) and CAPE
   (≈3°/nT, B2). This justifies treating orientation as a separate budget line.
4. **Depth (normal) error has no measured value.** We sweep it, and flag it as the biggest gap in the
   literature budget.
5. **SQUID-like noise is a choice that changes the break-even point.** (a) Same noise as the OPMs
   isolates geometry. (b) SQUID 3 fT/√Hz vs OPM noise from data is more realistic but favours SQUIDs.
   Proposal: report both, with (b) as the headline. Decide in S2.

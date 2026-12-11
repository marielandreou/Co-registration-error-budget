# Project brief

## Question
How large can each component of the co-registration error be (rigid translation, rigid rotation,
sensor-wise position, sensor-wise orientation) before an OPM array loses its accuracy advantage,
and does HFC make orientation errors more costly than localisation studies suggest?

## Positioning
Zetter et al. 2018 (Brain Topogr 31:931-948, doi:10.1007/s10548-018-0656-5) estimated
co-registration requirements for a *hypothetical* on-scalp array. New here:
1. a **real** OPM array (UCL/FIL helmet geometry and anatomy, `mne.datasets.ucl_opm_auditory`, sub-002);
2. an **error budget**: the co-registration chain split into components, and how they add up;
3. an **OPM-specific twist**: orientation errors interacting with HFC interference removal;
4. a **real-data check** on the recorded M100.
(Exact summary of Zetter et al. 2018 findings: to be written in S1.)

## Hypotheses
- **H1** Position errors matter more than orientation errors for localisation; superficial sources suffer most.
- **H2** Rigid errors mainly BIAS estimates (shift ~ displacement); sensor-wise random errors mainly
  SCATTER them and partly average out over many sensors.
- **H3** Localisation errors from independent components add approximately in quadrature, so an
  error-budget table predicts the total. Test explicitly; report where it fails and why.
- **H4** With HFC, a wrong sensor orientation leaves residual interference
  (~ interference field x orientation error), so the tolerable orientation error is much smaller in a
  realistic OPM pipeline than for localisation alone.

## Design (summary)
- Geometry: real OPM positions/orientations, BEM, oct-6 source space, trans (sub-002).
- Baseline: SQUID-like array = same sensors moved outward along their normals by a cited
  SQUID sensor-scalp distance (optional: Vectorview geometry from `sample`).
- Truth vs model: simulate with true geometry, localise with perturbed geometry.
- Avoid inverse crime: off-grid / denser sources, noise covariance from the real baseline.
- Error sweeps (random directions, N repetitions): rigid translation 0-10 mm, rotation 0-5 deg;
  sensor-wise position RMS 0-10 mm (tangential and normal separately); orientation RMS 0-15 deg;
  combinations for H3. Ranges anchored to cited measured errors where possible.
- Sources: whole-cortex sample + auditory cortex (M100), realistic SNR.
- Inverse: `mne.fit_dipole`, dSPM (`mne.minimum_norm`); LCMV optional.
- H4: uniform + gradient interference of cited magnitude; HFC projector
  (`mne.preprocessing.compute_proj_hfc`) built from PERTURBED orientations; residual interference,
  M100 SNR, localisation.

## Metrics
Dipole and dSPM-peak localisation error (mm); forward-model relative error and topography
correlation; amplitude bias; spatial dispersion (optional); depth dependence and whole-cortex maps;
H4: residual interference (fT), M100 SNR. Statistics: fixed seeds, mean +/- 95% CI, effect sizes,
multiple-comparison correction where needed.

## Headline result
The co-registration **error budget**: for each component, the tolerable error that keeps
(a) localisation error below a stated threshold and (b) the OPM array better than the error-free
SQUID-like baseline ("break-even" error), for dipole fit vs dSPM. One table/figure plus whole-cortex
maps, and one sentence of the form: "to keep its advantage, this OPM array needs rigid errors < X mm
and orientation errors < Y deg when HFC is used".

## Anchor papers (to be verified in S1 before citing)
- Zetter et al. 2018, Brain Topogr 31(6):931-948, doi:10.1007/s10548-018-0656-5
- Iivanainen et al. 2017, NeuroImage 147:542-553, doi:10.1016/j.neuroimage.2016.12.048
- Zetter et al. 2019, Sci Rep 9:5490, doi:10.1038/s41598-019-41763-4
- Co-registration comparison of on-scalp MEG and MRI, Front Neurosci 2021, doi:10.3389/fnins.2021.706785 (authors to confirm)
- Tierney et al. 2021, NeuroImage 244:118484, doi:10.1016/j.neuroimage.2021.118484
- Seymour et al. 2022, NeuroImage 247:118834, doi:10.1016/j.neuroimage.2021.118834

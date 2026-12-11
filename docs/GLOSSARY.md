# Glossary

Plain-language definitions, added as each concept first appears (step in brackets).

**Co-registration** [S0]. Expressing the sensor positions/orientations and the brain (MRI) in one
common coordinate frame. Source localisation is only as good as this alignment: if the model
thinks a sensor is somewhere it is not, the inverse solution moves the source to compensate.

**OPM (optically pumped magnetometer)** [S0]. A small, room-temperature magnetometer that can sit
directly on the scalp, unlike SQUIDs, which sit inside a cryogenic dewar further from the head
(the cited SQUID sensor-scalp distance is set in S1). Closer means a stronger and more focal signal.

**Sensor vs channel** [S0]. One OPM *sensor* is a physical cell at one position; it can measure the
field along 1-3 axes, each a separate *channel*. Geometry errors move or tilt the whole sensor, so in
this project we always perturb all channels of one sensor together.

**Coordinate frames: device, head, MRI** [S0]. MNE keeps sensor positions in a *device* (or *head*)
frame and the anatomy in the *MRI* (FreeSurfer surface RAS) frame. The `trans` file is the rigid
head->MRI transform; a wrong `trans` is exactly a rigid co-registration error.

**BEM (boundary element model)** [S0]. The head model: nested surfaces (for MEG usually only the
inner skull) used to compute how a current source in the brain produces a field outside the head.

**Source space (oct-6)** [S0]. The set of candidate dipole locations on the cortical surface;
`oct-6` is a standard subdivision giving about 4,100 sources per hemisphere (~4.9 mm spacing).

**Forward model / lead field** [S0]. The matrix G that maps source currents to sensor measurements
(B = G q). It depends on sensor geometry, head model and source space; co-registration errors enter
the study as a mismatch between the true G and the G used for localisation.

**Rigid vs sensor-wise error** [S1]. A *rigid* error moves or rotates the whole helmet relative to the
head (every sensor by the same transform, e.g. a wrong `trans`). A *sensor-wise* error is independent
for each sensor (slot tolerance, depth, tilt). Zetter et al. 2018 studied only sensor-wise errors.

**RMS error** [S1]. Root-mean-square over sensors: sqrt(mean(e_i^2)). It is the standard way to state
"how big" a random error is, e.g. "4 mm RMS position error".

**Relative error (RE) and correlation (CC) of topographies** [S1]. Two forward-model metrics:
RE = ||t_true - t_model|| / ||t_true|| measures any change (amplitude and shape), while CC measures
only shape. Zetter et al. 2018 found that orientation errors change RE more than CC.

**Homogeneous field correction (HFC)** [S1]. Models external interference as a spatially uniform
field b, so each channel sees n_i . b (n_i = its sensitive axis). The projector M = I - N N^+ removes
it. It needs the sensor *orientations* only, so a wrong orientation leaves a residual ~ |b| x angle.

**Cross-axis projection error (CAPE)** [S1]. An OPM physics effect: a small static field along the
laser axis rotates the effective sensitive axis (about 3 deg per nT, Borna et al. 2022). It is a
physical source of sensor-wise orientation error that no ruler or scanner can see.

**Break-even error** [S1]. The co-registration error at which the OPM array, with that error, localises
exactly as well as the error-free SQUID-like array. Above it, the OPM advantage is lost.

**Dipole fit (ECD)** [S2]. Finds the single current dipole (position, orientation, moment) whose
forward field best matches the measured topography (least squares after noise whitening).
Goodness of fit (GOF) is the fraction of explained variance.

**Inverse crime** [S2]. Simulating and reconstructing with the same model (same grid, same forward,
no noise), which makes a method look better than it is. We simulate at off-grid cortical vertices,
add real noise, and keep simulation (true geometry) and fit (perturbed geometry) separate.

**Noise covariance** [S2]. The channel-by-channel covariance of the pre-stimulus baseline. It is used
to whiten data and forward model, so noisy channels count less; here it also generates realistic noise.

**Silent radial source** [S2]. In a spherical conductor a radially oriented dipole produces no
magnetic field outside, so MEG sees only the tangential part of the moment (checked in
tests/test_simulate.py). In a realistic BEM this holds approximately.

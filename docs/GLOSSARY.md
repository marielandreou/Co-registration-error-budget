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

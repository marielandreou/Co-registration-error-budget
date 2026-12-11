"""Controls 1 and 2 on a synthetic spherical head (no dataset needed).

These are *unit-level* versions of the controls; the real controls run on sub-002 in
notebooks/02_geometry_forward.ipynb.
"""

import mne
import numpy as np
from mne.transforms import Transform

from coregbudget.geometry import perturb_dev_head
from coregbudget.simulate import fit_dipoles, simulate_dipole_evoked
from test_geometry import make_info

IDENT = Transform("head", "mri", np.eye(4))
SPHERE = mne.make_sphere_model(r0=(0.0, 0.0, 0.0), head_radius=0.09, verbose="error")
POS = np.array([[0.02, 0.01, 0.06], [-0.03, 0.02, 0.055], [0.0, -0.035, 0.05]])
ORI = np.array([[1.0, 0, 0], [0, 1.0, 0], [1.0, 1.0, 0]])
ORI = ORI / np.linalg.norm(ORI, axis=1, keepdims=True)


def _cov(info, sigma=10e-15):
    return mne.make_ad_hoc_cov(info, std=dict(mag=sigma), verbose="error")


def test_control1_zero_error_noiseless():
    info = make_info(60)
    evs = simulate_dipole_evoked(POS, ORI, 20.0, info, IDENT, SPHERE)
    pos, _, amp, gof = fit_dipoles(evs, _cov(info), SPHERE, IDENT)
    err = np.linalg.norm(pos - POS, axis=1)
    assert np.all(err < 1e-3), err               # < 1 mm without noise
    # In a sphere the radial part of a dipole is magnetically silent, so only the
    # tangential part of the moment can be recovered.
    rhat = POS / np.linalg.norm(POS, axis=1, keepdims=True)
    tang = np.linalg.norm(ORI - np.sum(ORI * rhat, 1, keepdims=True) * rhat, axis=1)
    np.testing.assert_allclose(amp, 20e-9 * tang, rtol=0.02)


def test_control2_rigid_translation_shifts_dipole():
    info = make_info(60)
    evs = simulate_dipole_evoked(POS, ORI, 20.0, info, IDENT, SPHERE)
    t = np.array([0.005, 0.0, 0.0])               # model thinks helmet is 5 mm to +x
    pos, *_ = fit_dipoles(evs, _cov(info), SPHERE, IDENT, info_model=perturb_dev_head(info, t))
    shift = pos - POS
    # A conductor that is not translation-invariant (sphere) makes this approximate.
    assert np.all(shift[:, 0] > 0.6 * t[0]), shift
    assert np.all(np.linalg.norm(shift, axis=1) < 2.5 * np.linalg.norm(t)), shift


def test_hfc_projector_is_applied_to_simulated_data():
    info = make_info(60)
    projs = mne.preprocessing.compute_proj_hfc(info, order=1, verbose="error")
    with info._unlock():
        info["projs"] = projs
    evs = simulate_dipole_evoked(POS[:1], ORI[:1], 20.0, info, IDENT, SPHERE)
    N = np.array([ch["loc"][9:12] for ch in info["chs"]])  # (n_chan, 3) sensitive axes
    # projected data must be orthogonal to the homogeneous-field subspace span(N)
    resid = N.T @ evs[0].data[:, 0]
    assert np.linalg.norm(resid) < 1e-6 * np.linalg.norm(evs[0].data)


def test_fit_with_hfc_projector_in_info():
    """Regression test: simulated evokeds with projectors must still be fittable (Projection type kept)."""
    info = make_info(60)
    with info._unlock():
        info["projs"] = mne.preprocessing.compute_proj_hfc(info, order=1, verbose="error")
    evs = simulate_dipole_evoked(POS, ORI, 20.0, info, IDENT, SPHERE)
    assert all(isinstance(p, mne.Projection) for p in evs[0].info["projs"])
    pos, *_ = fit_dipoles(evs, _cov(info), SPHERE, IDENT)
    assert np.all(np.linalg.norm(pos - POS, axis=1) < 2e-3)

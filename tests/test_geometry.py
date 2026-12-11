"""Geometry tests on a synthetic spherical head (no dataset needed)."""

import mne
import numpy as np
import pytest
from mne.transforms import Transform

from coregbudget.geometry import (
    channel_geometry, perturb_dev_head, sensor_groups, sensor_positions,
    sensor_scalp_distances, signed_scalp_distance, squid_like_info,
)

R_SCALP = 0.09    # m
STANDOFF = 0.006  # m, sensor centre to scalp


def fib_sphere(n, r):
    i = np.arange(n) + 0.5
    phi = np.arccos(1 - 2 * i / n)
    th = np.pi * (1 + 5 ** 0.5) * i
    u = np.c_[np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)]
    return u * r, u


def _tangent(u):
    a = np.array([1.0, 0, 0]) if abs(u[0]) < 0.9 else np.array([0, 1.0, 0])
    t = np.cross(u, a)
    return t / np.linalg.norm(t)


def make_info(n_sensors=40, dual_axis=True):
    """Dual-axis OPM-like array on the upper hemisphere: radial + tangential channel per sensor."""
    _, u = fib_sphere(2 * n_sensors, 1.0)
    u = u[u[:, 2] > 0][:n_sensors]
    names, locs = [], []
    for k, uk in enumerate(u):
        axes = [("RAD", uk)] + ([("TAN", _tangent(uk))] if dual_axis else [])
        for lab, ez in axes:
            ex = _tangent(ez); ey = np.cross(ez, ex)
            names.append(f"S{k:02d}-{lab}")
            locs.append(np.r_[uk * (R_SCALP + STANDOFF), ex, ey, ez])
    info = mne.create_info(names, 1000.0, "mag")
    with info._unlock():
        for ch, loc in zip(info["chs"], locs):
            ch["loc"][:] = loc
        info["dev_head_t"] = Transform("meg", "head", np.eye(4))
    return info


@pytest.fixture(scope="module")
def scalp():
    rr, nn = fib_sphere(10000, R_SCALP)  # ~3 mm vertex spacing
    return {"rr": rr, "nn": nn}


IDENT = Transform("head", "mri", np.eye(4))


def test_sensor_grouping():
    info = make_info(30)
    ids = sensor_groups(info)
    assert ids.max() + 1 == 30
    assert np.all(np.bincount(ids) == 2)  # two channels (RAD, TAN) per sensor


def test_signed_distance_on_sphere(scalp):
    _, u = fib_sphere(50, 1.0)
    for d_true in (0.0, 0.006, 0.02, -0.003):
        d, _ = signed_scalp_distance(u * (R_SCALP + d_true), scalp)
        np.testing.assert_allclose(d, d_true, atol=2e-4)  # < 0.2 mm


def test_sensor_scalp_distance(scalp):
    d = sensor_scalp_distances(make_info(), IDENT, scalp)
    np.testing.assert_allclose(d, STANDOFF, atol=2e-4)


def test_squid_like_moves_whole_sensors_keeps_orientation(scalp):
    info = make_info()
    sq = squid_like_info(info, IDENT, scalp, distance=0.020)
    np.testing.assert_allclose(sensor_scalp_distances(sq, IDENT, scalp), 0.020, atol=3e-4)
    p0, o0 = channel_geometry(info)
    p1, o1 = channel_geometry(sq)
    np.testing.assert_array_equal(o0, o1)
    ids = sensor_groups(info)
    shift = p1 - p0
    for k in range(ids.max() + 1):  # all channels of one sensor moved identically
        np.testing.assert_allclose(shift[ids == k] - shift[ids == k][0], 0, atol=1e-12)
    np.testing.assert_array_equal(sensor_groups(sq), ids)


def test_squid_like_respects_frames(scalp):
    """Same physical result when the device frame is rotated+translated relative to head/MRI."""
    info = make_info()
    ang = np.deg2rad(20)
    R = np.array([[np.cos(ang), -np.sin(ang), 0], [np.sin(ang), np.cos(ang), 0], [0, 0, 1]])
    T = np.eye(4); T[:3, :3] = R; T[:3, 3] = [0.01, -0.02, 0.005]
    info2 = info.copy()
    with info2._unlock():  # express sensors in a device frame: p_dev = T^-1 p_head
        Ti = np.linalg.inv(T)
        for ch in info2["chs"]:
            ch["loc"][:3] = Ti[:3, :3] @ ch["loc"][:3] + Ti[:3, 3]
            for sl in (slice(3, 6), slice(6, 9), slice(9, 12)):
                ch["loc"][sl] = Ti[:3, :3] @ ch["loc"][sl]
        info2["dev_head_t"] = Transform("meg", "head", T)
    np.testing.assert_allclose(sensor_scalp_distances(info2, IDENT, scalp), STANDOFF, atol=2e-4)
    sq = squid_like_info(info2, IDENT, scalp, 0.020)
    np.testing.assert_allclose(sensor_scalp_distances(sq, IDENT, scalp), 0.020, atol=3e-4)


def test_perturb_dev_head_translates_sensors_in_head_frame():
    info = make_info(10)
    t = np.array([0.003, -0.002, 0.001])
    pert = perturb_dev_head(info, translation=t)
    _, c0 = sensor_positions(info)
    _, c1 = sensor_positions(pert)
    np.testing.assert_array_equal(c0, c1)  # device-frame locs untouched
    dh = pert["dev_head_t"]["trans"]
    np.testing.assert_allclose((dh[:3, :3] @ c0.T).T + dh[:3, 3] - c0, np.tile(t, (10, 1)), atol=1e-12)

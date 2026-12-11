"""Sensor geometry: loading, frames, sensors vs channels, scalp distances, SQUID-like array.

Conventions
-----------
* MNE stores each channel's geometry in ``ch['loc']`` = [r0 (3), ex (3), ey (3), ez (3)] in the
  *device* frame, metres. For a magnetometer the sensitive axis is ez (``loc[9:12]``).
* ``info['dev_head_t']`` maps device -> head; ``trans`` maps head -> MRI (FreeSurfer surface RAS).
* For ``ucl_opm_auditory`` the sensors are already in scanner RAS and the MNE tutorial treats device
  == head; ``trans`` (scanner RAS -> surface RAS) is built from the T1.mgz header (``make_trans``).
* A *sensor* is a physical OPM cell. Channels that share one position (to ``tol``) belong to the
  same sensor and are always moved together.
"""

from __future__ import annotations

from pathlib import Path

import mne
import numpy as np
from mne.transforms import Transform, apply_trans, invert_transform
from scipy.spatial import cKDTree

# ---------------------------------------------------------------- loading


def make_trans(t1_path: str | Path) -> Transform:
    """head (= scanner RAS) -> MRI (surface RAS) from the T1 header, as in the MNE 1.13.2 tutorial."""
    import nibabel as nib

    mri = nib.load(str(t1_path))
    t = mri.header.get_vox2ras_tkr() @ np.linalg.inv(mri.affine)
    t[:3, 3] /= 1000.0  # nibabel mm -> MNE m
    return Transform("head", "mri", t)


def tutorial_bads(raw) -> list[str]:
    """Channels marked bad in the MNE tutorial: all 'Flux*' channels and G2-17-TAN."""
    picks = mne.pick_channels_regexp(raw.ch_names, regexp="Flux.")
    bads = [raw.ch_names[i] for i in picks]
    if "G2-17-TAN" in raw.ch_names:
        bads.append("G2-17-TAN")
    return bads


# ---------------------------------------------------------------- channels -> sensors


def meg_picks(info) -> np.ndarray:
    """Good, non-reference MEG channels."""
    return mne.pick_types(info, meg=True, ref_meg=False, exclude="bads")


def channel_geometry(info, picks=None) -> tuple[np.ndarray, np.ndarray]:
    """Positions (n, 3) and sensitive axes (n, 3) of the picked channels, device frame."""
    picks = meg_picks(info) if picks is None else np.asarray(picks)
    locs = np.array([info["chs"][p]["loc"] for p in picks])
    return locs[:, :3].copy(), locs[:, 9:12].copy()


def sensor_groups(info, picks=None, tol: float = 1e-4) -> np.ndarray:
    """Sensor index (0..n_sensors-1) for each picked channel; channels within ``tol`` m share one."""
    pos, _ = channel_geometry(info, picks)
    ids = -np.ones(len(pos), int)
    centres: list[np.ndarray] = []
    for i, p in enumerate(pos):
        for k, c in enumerate(centres):
            if np.linalg.norm(p - c) < tol:
                ids[i] = k
                break
        else:
            centres.append(p)
            ids[i] = len(centres) - 1
    return ids


def sensor_positions(info, picks=None, tol: float = 1e-4) -> tuple[np.ndarray, np.ndarray]:
    """(sensor_ids per channel, sensor centre positions (n_sensors, 3)), device frame."""
    pos, _ = channel_geometry(info, picks)
    ids = sensor_groups(info, picks, tol)
    centres = np.array([pos[ids == k].mean(0) for k in range(ids.max() + 1)])
    return ids, centres


def device_to_mri(info, trans: Transform | None) -> np.ndarray:
    """4x4 device -> MRI transform (identity trans if None)."""
    dev_head = info["dev_head_t"]["trans"] if info["dev_head_t"] is not None else np.eye(4)
    head_mri = np.eye(4) if trans is None else trans["trans"]
    return head_mri @ dev_head


# ---------------------------------------------------------------- scalp


def head_surface(subject: str, subjects_dir: str | Path) -> dict:
    """Scalp surface (MRI frame, metres) with vertex normals, via mne.get_head_surf."""
    surf = mne.get_head_surf(subject, subjects_dir=subjects_dir, verbose="error")
    return {"rr": np.asarray(surf["rr"]), "nn": np.asarray(surf["nn"])}


def signed_scalp_distance(points_mri: np.ndarray, surf: dict) -> tuple[np.ndarray, np.ndarray]:
    """Signed distance (m) of points to the scalp, positive outside, and the nearest-vertex index.

    Uses the nearest vertex and its outward normal: d = (p - v) . n. On a mesh with a few-mm vertex
    spacing this is accurate to well under a millimetre for points near the surface along the
    normal (tested in tests/test_geometry.py on a sphere).
    """
    tree = cKDTree(surf["rr"])
    _, idx = tree.query(points_mri)
    d = np.einsum("ij,ij->i", points_mri - surf["rr"][idx], surf["nn"][idx])
    return d, idx


def sensor_scalp_distances(info, trans, surf: dict, picks=None) -> np.ndarray:
    """Signed sensor-centre-to-scalp distance (m) for each sensor."""
    _, centres = sensor_positions(info, picks)
    return signed_scalp_distance(apply_trans(device_to_mri(info, trans), centres), surf)[0]


# ---------------------------------------------------------------- SQUID-like baseline


def squid_like_info(info, trans, surf: dict, distance: float, picks=None):
    """Copy of ``info`` with every sensor moved along the outward scalp normal to ``distance`` (m).

    All channels of one sensor move together; orientations are unchanged. This is the
    "same sensors, further away" baseline (distance from config: geometry.squid_like_scalp_distance_mm).
    """
    picks = meg_picks(info) if picks is None else np.asarray(picks)
    info = info.copy()
    ids, centres = sensor_positions(info, picks)
    d2m = device_to_mri(info, trans)
    c_mri = apply_trans(d2m, centres)
    d, idx = signed_scalp_distance(c_mri, surf)
    shift_mri = (distance - d)[:, None] * surf["nn"][idx]          # (n_sensors, 3)
    shift_dev = shift_mri @ np.linalg.inv(d2m)[:3, :3].T           # rotate back (vector, no translation)
    with info._unlock():
        for ch_i, s in zip(picks, ids):
            info["chs"][ch_i]["loc"][:3] += shift_dev[s]
    return info


def perturb_dev_head(info, translation=(0.0, 0.0, 0.0), rotation=None):
    """Copy of ``info`` whose dev_head_t is composed with a rigid error (head frame, metres).

    The *model* then believes the helmet sits at a different place on the head: a rigid
    co-registration error. ``rotation`` is a 3x3 matrix about the head-frame origin (or None).
    """
    info = info.copy()
    err = np.eye(4)
    if rotation is not None:
        err[:3, :3] = rotation
    err[:3, 3] = translation
    dh = info["dev_head_t"]["trans"] if info["dev_head_t"] is not None else np.eye(4)
    with info._unlock():
        info["dev_head_t"] = Transform("meg", "head", err @ dh)
    return info


def head_to_mri_points(trans: Transform, pts_head: np.ndarray) -> np.ndarray:
    return apply_trans(trans, pts_head)


def mri_to_head_points(trans: Transform, pts_mri: np.ndarray) -> np.ndarray:
    return apply_trans(invert_transform(trans), pts_mri)

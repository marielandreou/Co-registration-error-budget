"""Off-grid dipole sources, simulation with the TRUE geometry, dipole fits with a MODEL geometry."""

from __future__ import annotations

import copy
import hashlib
from pathlib import Path

import mne
import numpy as np
from mne.transforms import apply_trans, invert_transform


def offgrid_sources(src, n: int, rng: np.random.Generator, trans, vertices_pool=None):
    """Pick ``n`` cortical vertices that are NOT in the source space (off-grid), head frame.

    ``src[h]['rr']`` holds every white-matter vertex; only ``src[h]['vertno']`` are used by the
    inverse grid. Sampling the unused vertices avoids the inverse crime for distributed methods.
    Returns (pos_head (n,3) m, ori_head (n,3) unit normals, hemi (n,), vertex index (n,)).
    """
    cands = []
    for h, s in enumerate(src):
        unused = np.setdiff1d(np.arange(s["np"]), s["vertno"])
        if vertices_pool is not None:
            unused = np.intersect1d(unused, vertices_pool[h])
        cands += [(h, v) for v in unused]
    pick = rng.choice(len(cands), size=n, replace=False)
    hemi = np.array([cands[i][0] for i in pick])
    vert = np.array([cands[i][1] for i in pick])
    pos_mri = np.array([src[h]["rr"][v] for h, v in zip(hemi, vert)])
    ori_mri = np.array([src[h]["nn"][v] for h, v in zip(hemi, vert)])
    inv = invert_transform(trans)
    pos = apply_trans(inv, pos_mri)
    ori = ori_mri @ inv["trans"][:3, :3].T
    return pos, ori / np.linalg.norm(ori, axis=1, keepdims=True), hemi, vert


def simulate_dipole_evoked(pos, ori, amp_nAm, info, trans, bem, cov=None, nave=1, rng=None):
    """One single-time-sample Evoked per source, simulated with the geometry in ``info`` (truth).

    Returns a list of Evoked. If ``cov`` is given, noise ~ N(0, cov / nave) is added.
    """
    n = len(pos)
    dip = mne.Dipole(np.zeros(n), pos, np.full(n, amp_nAm * 1e-9), ori, np.full(n, 100.0))
    fwd, stc = mne.make_forward_dipole(dip, bem, info, trans, verbose="error")
    G = fwd["sol"]["data"]  # (n_chan, n_dip), fixed orientation, unit moment
    sim_info = mne.pick_info(info, mne.pick_channels(info["ch_names"], fwd["info"]["ch_names"], ordered=True))
    # Projectors (e.g. HFC) present in info are applied to the simulated data, exactly as they
    # were applied to the real data. Mark them inactive so apply_proj() really projects.
    with sim_info._unlock():
        sim_info["projs"] = [copy.deepcopy(p) for p in sim_info["projs"]]  # dict.copy() would drop the Projection type
        for p in sim_info["projs"]:
            p["active"] = False
    evokeds = []
    for k in range(n):
        data = G[:, [k]] * amp_nAm * 1e-9
        ev = mne.EvokedArray(data, sim_info.copy(), tmin=0.0, nave=nave, verbose="error")
        if cov is not None:
            ev = mne.simulation.add_noise(ev, cov, rng=rng, verbose="error")
        if ev.info["projs"]:
            ev.apply_proj(verbose="error")
        evokeds.append(ev)
    return evokeds


def fit_dipoles(evokeds, cov, bem, trans, info_model=None):
    """Fit one dipole per Evoked. ``info_model`` (perturbed geometry) replaces the evoked's info."""
    pos, ori, amp, gof = [], [], [], []
    for ev in evokeds:
        if info_model is not None:
            ev = ev.copy()
            ch = mne.pick_channels(info_model["ch_names"], ev.ch_names, ordered=True)
            with ev.info._unlock():
                for i, c in enumerate(ch):
                    ev.info["chs"][i]["loc"] = info_model["chs"][c]["loc"].copy()
                ev.info["dev_head_t"] = info_model["dev_head_t"]
        dip, _ = mne.fit_dipole(ev, cov, bem, trans, verbose="error")
        pos.append(dip.pos[0]); ori.append(dip.ori[0]); amp.append(dip.amplitude[0]); gof.append(dip.gof[0])
    return np.array(pos), np.array(ori), np.array(amp), np.array(gof)


def geometry_key(info, trans, *paths) -> str:
    """Hash of channel geometry + dev_head_t + trans + file names, for forward-model caching."""
    h = hashlib.sha1()
    for ch in info["chs"]:
        h.update(ch["ch_name"].encode()); h.update(np.round(ch["loc"], 9).tobytes())
    h.update(np.round(info["dev_head_t"]["trans"], 9).tobytes())
    h.update(np.round(trans["trans"], 9).tobytes())
    for p in paths:
        h.update(str(Path(p).name).encode())
    return h.hexdigest()[:16]


def cached_forward(info, trans, src, bem, cache_dir, tag="fwd"):
    """make_forward_solution with an on-disk cache keyed by geometry_key."""
    cache_dir = Path(cache_dir); cache_dir.mkdir(parents=True, exist_ok=True)
    key = geometry_key(info, trans, src, bem)
    f = cache_dir / f"{tag}-{key}-fwd.fif"
    if f.exists():
        return mne.read_forward_solution(f, verbose="error")
    fwd = mne.make_forward_solution(info, trans, src, bem, meg=True, eeg=False, verbose="error")
    mne.write_forward_solution(f, fwd, overwrite=True, verbose="error")
    return fwd

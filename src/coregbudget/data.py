"""Locate the UCL OPM auditory dataset (mne.datasets.ucl_opm_auditory)."""

from __future__ import annotations

from pathlib import Path

import mne


def data_path(download: bool = False) -> Path | None:
    """Return the dataset root, or None if it is not on disk and download=False.

    Uses MNE's own config (MNE_DATASETS_UCL_OPM_AUDITORY_PATH / MNE_DATA), so the
    data live outside the repo and are never committed.
    """
    p = mne.datasets.ucl_opm_auditory.data_path(download=download, verbose=False)
    # with download=False MNE returns "" or "." when the data are missing
    p = Path(p) if str(p) not in ("", ".") else None
    if p is None or not p.is_dir() or not any(p.iterdir()):
        return None
    return p


def subject_files(root: Path, subject: str = "sub-002") -> dict[str, Path]:
    """Paths used in this project.

    Layout taken from the MNE 1.13.2 tutorial
    tutorials/preprocessing/80_opm_processing.py (lines 36-41, 253-261).
    Note: that tutorial builds head->MRI ``trans`` from the T1.mgz header
    (head frame = scanner RAS); we will reproduce and check this in S2.
    """
    subjects_dir = root / "derivatives" / "freesurfer" / "subjects"
    bem_dir = subjects_dir / subject / "bem"
    return {
        "raw": root / subject / "ses-001" / "meg" / f"{subject}_ses-001_task-aef_run-001_meg.bin",
        "subjects_dir": subjects_dir,
        "t1": subjects_dir / subject / "mri" / "T1.mgz",
        "bem_sol": bem_dir / f"{subject}-5120-bem-sol.fif",
        "src_oct6": bem_dir / f"{subject}-oct-6-src.fif",
    }

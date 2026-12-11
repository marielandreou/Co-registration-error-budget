"""Download mne.datasets.ucl_opm_auditory and save sys_info for this machine.

Usage (from the repo root, inside the conda env):
    python scripts/download_data.py --label laptop
"""

import argparse
from pathlib import Path

import mne

from coregbudget.config import path
from coregbudget.data import data_path, subject_files
from coregbudget.envinfo import save_sys_info

ap = argparse.ArgumentParser()
ap.add_argument("--label", default="laptop", help="name for results/env/sys_info_<label>.txt")
args = ap.parse_args()

print("sys_info ->", save_sys_info(path("results_dir") / "env", args.label))
root = data_path(download=True)
print("dataset root:", root)
for k, v in subject_files(root).items():
    print(f"  {k}: {v}  exists={Path(v).exists()}")
size = sum(f.stat().st_size for f in Path(root).rglob("*") if f.is_file())
print(f"dataset size on disk: {size / 1e9:.2f} GB")
print("MNE", mne.__version__)

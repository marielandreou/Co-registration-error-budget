import mne
import pytest
from packaging.version import Version

from coregbudget.data import data_path, subject_files


def test_mne_version():
    assert Version(mne.__version__) >= Version("1.13")


@pytest.mark.data
def test_dataset_layout():
    root = data_path(download=False)
    if root is None:
        pytest.skip("ucl_opm_auditory not downloaded (run scripts/download_data.py)")
    files = subject_files(root)
    for key, f in files.items():
        assert f.exists(), f"{key}: {f}"

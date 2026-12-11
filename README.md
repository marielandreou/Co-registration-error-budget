# Co-registration error budget for OPM-MEG

**How accurately must we know where OPM sensors are?** A reproducible MNE-Python simulation study,
on the real UCL/FIL OPM array (`mne.datasets.ucl_opm_auditory`, sub-002), validated on the recorded
auditory M100. See [`docs/PROJECT_BRIEF.md`](docs/PROJECT_BRIEF.md) and
[`docs/PROJECT_STATUS.md`](docs/PROJECT_STATUS.md).

> Status: S0 (setup). No results yet.

## Quick start (Ubuntu, conda)

```bash
git clone https://github.com/marielandreou/co-registration-error-budget.git
cd co-registration-error-budget
conda env create -f environment.yml
conda activate coregbudget
pip install -e .
python -m ipykernel install --user --name coregbudget
pytest -q                                   # data test is skipped until the download
python scripts/download_data.py --label laptop   # downloads ucl_opm_auditory to ~/mne_data, writes results/env/sys_info_laptop.txt
pytest -q                                   # now all tests should pass
# if pytest fails loading a 'launch_testing' plugin (ROS on PYTHONPATH):
# PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q
```

## Layout

```
config.yaml            every parameter, with value and source
environment.yml        conda environment (MNE >= 1.13)
src/coregbudget/       reusable code (config + seeds, data paths, environment info, ...)
tests/                 pytest tests
scripts/               command-line helpers (dataset download)
notebooks/NN_*.ipynb   one numbered notebook per step, committed executed
results/  figures/  reports/
docs/                  ABOUT_ME, PROJECT_BRIEF, PROJECT_STATUS, GLOSSARY
CLAUDE.md              working rules for this project
```

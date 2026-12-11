# Project status

Working rhythm: one step per work session, stop for Mariel's OK after each step.

| Step | Session | Status | Key outputs | Controls | Notes / doubts |
|---|---|---|---|---|---|
| S0 Setup | 1 | Done (laptop 2026-12-12: dataset 1.41 GB, all 5 files found, 15/15 tests pass) | Repo structure, `environment.yml`, `config.yaml`, `src/coregbudget` (config, data, envinfo), 6 pytest tests (5 pass, 1 skipped until data), `results/env/sys_info_cloud.txt`, `notebooks/00_setup.ipynb` | n/a | Cloud sandbox blocks osf.io; data run on the laptop. Laptop has ROS on PYTHONPATH: run tests with PYTEST_DISABLE_PLUGIN_AUTOLOAD=1. MNE tutorial builds trans from the T1.mgz header: check in S2. |
| S1 Literature and positioning | 2 | Done (OK 2026-12-11) | `docs/S1_LITERATURE.md` (6 anchors verified + 6 extra papers, Zetter 2018 summary, parameter table), `config.yaml` filled with cited values, `reports/references.bib`, 6 glossary entries | n/a | A5 numbers via summarising fetch, spot-check; Pang 2022 closed access; no measured depth error; interference gradient [UNVERIFIED], to estimate from data |
| S2 Geometry and forward models | 3 | Code ready, waiting for laptop run | `src/coregbudget/geometry.py`, `simulate.py`, `notebooks/02_geometry_forward.ipynb`; 9 new synthetic tests (controls 1-2 pass on a sphere: noiseless error < 1 mm; 5 mm translation gives 4.6-6.2 mm shift) | 1, 2, 3 pending on real data | tutorial assumes device == head frame; RAM: resample to 1 kHz |
| S3 Error generators | 4 | Not started | | | |
| S4 Inverse methods and metrics | 5 | Not started | | 1 | |
| S5 Sweeps (H1-H3) | 6-7 | Not started | | 4 | quick mode first, run-time estimate before full run |
| S6 HFC interaction (H4) | 8 | Not started | | | |
| S7 Real-data check | 9 | Not started | | | |
| S8 Statistics and figures | 10 | Not started | | | |
| S9 Write-up | 11-12 | Not started | | | report, slides, README |

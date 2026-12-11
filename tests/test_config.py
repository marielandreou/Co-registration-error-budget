import numpy as np
import pytest

from coregbudget.config import load_config, repo_root, rng


def test_config_loads_and_has_core_sections():
    cfg = load_config()
    for key in ["seeds", "paths", "dataset", "geometry", "errors", "inverse"]:
        assert key in cfg
    assert cfg["dataset"]["subject"] == "sub-002"
    assert (repo_root() / "config.yaml").is_file()


def test_rng_is_reproducible_and_streams_differ():
    a1 = rng("rigid").standard_normal(5)
    a2 = rng("rigid").standard_normal(5)
    b = rng("sensorwise").standard_normal(5)
    np.testing.assert_array_equal(a1, a2)
    assert not np.allclose(a1, b)


def test_rng_list_stream_needs_index():
    with pytest.raises(ValueError):
        rng("seed_stability")


def test_sweep_ranges_are_sane():
    err = load_config()["errors"]
    for spec in [err["rigid_translation_mm"], err["rigid_rotation_deg"],
                 err["sensor_orientation_rms_deg"]]:
        assert spec["min"] == 0 and spec["max"] > 0 and spec["n_levels"] >= 2

"""Load config.yaml and derive reproducible random generators."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import yaml


def repo_root() -> Path:
    """Return the repository root (the folder that holds config.yaml)."""
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "config.yaml").is_file():
            return parent
    raise FileNotFoundError("config.yaml not found above " + str(here))


@lru_cache(maxsize=None)
def _load(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_config(path: str | Path | None = None) -> dict:
    """Return the parsed config.yaml as a dict (cached; do not mutate)."""
    path = Path(path) if path is not None else repo_root() / "config.yaml"
    return _load(str(path.resolve()))


def rng(stream: str, cfg: dict | None = None, extra: int = 0) -> np.random.Generator:
    """Independent, reproducible RNG for one named stream.

    The seed is ``seeds.master + seeds.offsets[stream] + extra``, so each
    experiment (sources, noise, rigid, ...) has its own stream and changing one
    experiment never changes the random numbers of another.
    """
    cfg = cfg if cfg is not None else load_config()
    seeds = cfg["seeds"]
    offset = seeds["offsets"][stream]
    if isinstance(offset, list):
        raise ValueError(f"stream {stream!r} has several seeds; pass extra=index and pick one")
    return np.random.default_rng(int(seeds["master"]) + int(offset) + int(extra))


def path(key: str, cfg: dict | None = None) -> Path:
    """Absolute path for a ``paths.<key>`` entry, created if missing."""
    cfg = cfg if cfg is not None else load_config()
    p = repo_root() / cfg["paths"][key]
    p.mkdir(parents=True, exist_ok=True)
    return p

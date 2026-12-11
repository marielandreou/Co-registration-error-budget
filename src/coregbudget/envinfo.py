"""Save mne.sys_info() and package versions for reproducibility."""

from __future__ import annotations

import io
import platform
from contextlib import redirect_stdout
from datetime import datetime, timezone
from pathlib import Path

import mne


def sys_info_text() -> str:
    buf = io.StringIO()
    with redirect_stdout(buf):
        mne.sys_info()
    return buf.getvalue()


def save_sys_info(out_dir: str | Path, label: str) -> Path:
    """Write results/env/sys_info_<label>.txt and return its path."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"sys_info_{label}.txt"
    header = (
        f"# label: {label}\n"
        f"# written: {datetime.now(timezone.utc).isoformat(timespec='seconds')}\n"
        f"# host platform: {platform.platform()}\n\n"
    )
    out.write_text(header + sys_info_text(), encoding="utf-8")
    return out

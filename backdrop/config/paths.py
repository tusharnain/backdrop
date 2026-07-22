"""XDG Base Directory-compliant path resolution.

We follow the XDG spec exactly rather than dumping under ``~/.backdrop``.
That means users can move state around by setting ``XDG_CONFIG_HOME`` etc.,
and system administrators can predict where files live.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from backdrop.constants import (
    APP_ID,
    CACHE_DIR_NAME,
    CONFIG_FILE_NAME,
    HISTORY_DB_NAME,
)


def _xdg_dir(env_var: str, default_subpath: str) -> Path:
    """Return an XDG-style base dir, honouring the env var if set."""
    override = os.environ.get(env_var)
    if override:
        return Path(override).expanduser()
    return Path.home() / default_subpath


@dataclass(frozen=True, slots=True)
class BackdropPaths:
    """All filesystem locations Backdrop cares about."""

    config_dir: Path
    cache_dir: Path
    data_dir: Path
    state_dir: Path

    @property
    def config_file(self) -> Path:
        return self.config_dir / CONFIG_FILE_NAME

    @property
    def history_db(self) -> Path:
        return self.data_dir / HISTORY_DB_NAME

    @property
    def downloads_dir(self) -> Path:
        return self.cache_dir / CACHE_DIR_NAME

    @property
    def log_file(self) -> Path:
        return self.state_dir / "backdrop.log"

    def ensure_all(self) -> None:
        """Create every directory if it does not exist."""
        for directory in (
            self.config_dir,
            self.cache_dir,
            self.data_dir,
            self.state_dir,
            self.downloads_dir,
        ):
            directory.mkdir(parents=True, exist_ok=True)


def get_config_paths() -> BackdropPaths:
    """Resolve XDG paths for the current user, name-spaced under APP_ID."""
    return BackdropPaths(
        config_dir=_xdg_dir("XDG_CONFIG_HOME", ".config") / APP_ID,
        cache_dir=_xdg_dir("XDG_CACHE_HOME", ".cache") / APP_ID,
        data_dir=_xdg_dir("XDG_DATA_HOME", ".local/share") / APP_ID,
        state_dir=_xdg_dir("XDG_STATE_HOME", ".local/state") / APP_ID,
    )

"""Shared pytest fixtures."""

from __future__ import annotations

from pathlib import Path

import pytest

from backdrop.config.paths import BackdropPaths


@pytest.fixture
def isolated_paths(tmp_path: Path) -> BackdropPaths:
    """A :class:`BackdropPaths` pointing entirely at a tmp directory."""
    paths = BackdropPaths(
        config_dir=tmp_path / "config",
        cache_dir=tmp_path / "cache",
        data_dir=tmp_path / "data",
        state_dir=tmp_path / "state",
    )
    paths.ensure_all()
    return paths

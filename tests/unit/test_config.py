"""Tests for the config subsystem."""

from __future__ import annotations

from pathlib import Path

import pytest

from backdrop.config.loader import ConfigLoader
from backdrop.config.paths import BackdropPaths
from backdrop.config.schema import Config, LocalFolderConfig
from backdrop.core.enums import OrderMode, ProviderKind


def test_default_config_is_created_when_missing(isolated_paths: BackdropPaths) -> None:
    loader = ConfigLoader(paths=isolated_paths)
    config = loader.load()

    assert isolated_paths.config_file.exists()
    assert isinstance(config, Config)
    assert config.schedule.order_mode is OrderMode.RANDOM
    assert config.schema_version == 1


def test_save_and_reload_roundtrip(isolated_paths: BackdropPaths, tmp_path: Path) -> None:
    loader = ConfigLoader(paths=isolated_paths)
    config = loader.load()
    config.folders.append(LocalFolderConfig(path=tmp_path / "walls"))
    config.schedule.interval_seconds = 900

    loader.save(config)
    reloaded = loader.load()

    assert reloaded.schedule.interval_seconds == 900
    assert reloaded.folders[0].path == tmp_path / "walls"


def test_all_online_providers_present(isolated_paths: BackdropPaths) -> None:
    loader = ConfigLoader(paths=isolated_paths)
    config = loader.load()

    kinds = {p.kind for p in config.providers}
    assert ProviderKind.LOCAL not in kinds
    for kind in ProviderKind:
        if kind is ProviderKind.LOCAL:
            continue
        assert kind in kinds


def test_corrupt_file_is_recovered(isolated_paths: BackdropPaths) -> None:
    isolated_paths.config_file.write_text("this = is = not = toml", encoding="utf-8")

    loader = ConfigLoader(paths=isolated_paths)
    config = loader.load()

    assert isinstance(config, Config)
    assert isolated_paths.config_file.with_suffix(".toml.broken").exists()


def test_unknown_order_mode_falls_back_to_random(isolated_paths: BackdropPaths) -> None:
    isolated_paths.config_file.write_text(
        "schema_version = 1\n[schedule]\norder_mode = 'zigzag'\n",
        encoding="utf-8",
    )

    config = ConfigLoader(paths=isolated_paths).load()
    assert config.schedule.order_mode is OrderMode.RANDOM


@pytest.mark.parametrize("interval", [60, 900, 86_400])
def test_interval_persists(isolated_paths: BackdropPaths, interval: int) -> None:
    loader = ConfigLoader(paths=isolated_paths)
    config = loader.load()
    config.schedule.interval_seconds = interval
    loader.save(config)
    assert loader.load().schedule.interval_seconds == interval

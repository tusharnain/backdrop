"""Tests for the wallpaper setter layer."""

from __future__ import annotations

from pathlib import Path

import pytest

from backdrop.core.enums import DesktopEnvironment
from backdrop.exceptions import UnsupportedDesktopError, WallpaperApplyError
from backdrop.setters import create_setter
from backdrop.setters.detector import DesktopEnvDetector


def test_detector_returns_gnome_for_gnome_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("XDG_CURRENT_DESKTOP", "GNOME")
    monkeypatch.delenv("SWAYSOCK", raising=False)
    assert DesktopEnvDetector().detect() is DesktopEnvironment.GNOME


def test_detector_falls_back_to_unknown(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("XDG_CURRENT_DESKTOP", "XDG_SESSION_DESKTOP", "DESKTOP_SESSION", "SWAYSOCK"):
        monkeypatch.delenv(name, raising=False)
    assert DesktopEnvDetector().detect() is DesktopEnvironment.UNKNOWN


def test_create_setter_raises_when_desktop_unknown_and_no_feh(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("shutil.which", lambda _cmd: None)
    with pytest.raises(UnsupportedDesktopError):
        create_setter(DesktopEnvironment.UNKNOWN)


def test_apply_missing_file_raises(tmp_path: Path) -> None:
    from backdrop.setters.generic import FehSetter

    setter = FehSetter()
    missing = tmp_path / "does-not-exist.png"
    with pytest.raises(WallpaperApplyError):
        setter.apply(missing)

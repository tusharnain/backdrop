"""Sway / wlroots setter via ``swaybg``.

``swaybg`` is a foreground daemon — running a new instance replaces the
old wallpaper only if the old process is killed. We kill any previous
Backdrop-owned ``swaybg`` before starting a fresh one.
"""

from __future__ import annotations

import signal
import subprocess
from pathlib import Path

from backdrop.setters.base import BaseWallpaperSetter


class SwaySetter(BaseWallpaperSetter):
    """Apply wallpapers on Sway and other wlroots compositors."""

    name = "sway"
    required_binaries = ("swaybg",)

    _pid: int | None = None

    def _apply(self, image_path: Path) -> None:
        self._stop_previous()
        proc = subprocess.Popen(  # noqa: S603 — controlled arguments
            ("swaybg", "-i", str(image_path), "-m", "fill"),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        type(self)._pid = proc.pid

    def _stop_previous(self) -> None:
        pid = type(self)._pid
        if pid is None:
            return
        try:
            import os

            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        finally:
            type(self)._pid = None

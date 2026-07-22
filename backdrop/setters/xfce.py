"""XFCE setter via ``xfconf-query``.

XFCE stores one wallpaper property per monitor/workspace. We discover the
relevant properties dynamically so multi-monitor setups keep working.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from backdrop.exceptions import WallpaperApplyError
from backdrop.setters.base import BaseWallpaperSetter


class XfceSetter(BaseWallpaperSetter):
    """Apply wallpapers on XFCE."""

    name = "xfce"
    required_binaries = ("xfconf-query",)

    _CHANNEL = "xfce4-desktop"

    def _apply(self, image_path: Path) -> None:
        properties = self._discover_wallpaper_properties()
        if not properties:
            raise WallpaperApplyError("No XFCE 'last-image' properties found.")
        for prop in properties:
            self._run(
                (
                    "xfconf-query",
                    "-c",
                    self._CHANNEL,
                    "-p",
                    prop,
                    "-s",
                    str(image_path),
                )
            )

    def _discover_wallpaper_properties(self) -> list[str]:
        """List every ``.../last-image`` property in the desktop channel."""
        try:
            completed = subprocess.run(
                ("xfconf-query", "-c", self._CHANNEL, "-l"),
                capture_output=True,
                text=True,
                timeout=5,
                check=True,
            )
        except (FileNotFoundError, subprocess.SubprocessError) as exc:
            raise WallpaperApplyError(f"xfconf-query failed: {exc}") from exc

        return [
            line.strip()
            for line in completed.stdout.splitlines()
            if line.strip().endswith("last-image")
        ]

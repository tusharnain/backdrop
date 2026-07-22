"""KDE Plasma setter.

Modern Plasma ships ``plasma-apply-wallpaperimage`` which handles all
active screens. We prefer it and only fall back to the older
``qdbus`` + JavaScript trick if the newer tool is not present.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from backdrop.exceptions import WallpaperApplyError
from backdrop.setters.base import BaseWallpaperSetter


class KdeSetter(BaseWallpaperSetter):
    """Apply wallpapers on KDE Plasma."""

    name = "kde"
    required_binaries = ()  # discovered lazily below

    _PLASMA_APPLY = "plasma-apply-wallpaperimage"
    _QDBUS = "qdbus"

    def _apply(self, image_path: Path) -> None:
        if shutil.which(self._PLASMA_APPLY):
            self._run((self._PLASMA_APPLY, str(image_path)))
            return
        if shutil.which(self._QDBUS):
            self._apply_via_qdbus(image_path)
            return
        raise WallpaperApplyError(
            "KDE detected but neither 'plasma-apply-wallpaperimage' nor 'qdbus' found."
        )

    # ─── legacy path ─────────────────────────────────────────

    def _apply_via_qdbus(self, image_path: Path) -> None:
        """Fallback for Plasma <5.24 using the scripting interface."""
        script = (
            "var allDesktops = desktops();"
            "for (i=0; i<allDesktops.length; i++) {"
            "d = allDesktops[i];"
            "d.wallpaperPlugin = 'org.kde.image';"
            "d.currentConfigGroup = ['Wallpaper', 'org.kde.image', 'General'];"
            f"d.writeConfig('Image', 'file://{image_path}');"
            "}"
        )
        self._run(
            (
                self._QDBUS,
                "org.kde.plasmashell",
                "/PlasmaShell",
                "org.kde.PlasmaShell.evaluateScript",
                script,
            )
        )

"""Generic X11 fallback setter using ``feh``.

Selected for i3, bspwm, openbox, awesome, dwm, and any unknown desktop
where ``feh`` is installed.
"""

from __future__ import annotations

from pathlib import Path

from backdrop.setters.base import BaseWallpaperSetter


class FehSetter(BaseWallpaperSetter):
    """Set the root-window wallpaper with ``feh --bg-fill``."""

    name = "feh"
    required_binaries = ("feh",)

    def _apply(self, image_path: Path) -> None:
        self._run(("feh", "--no-fehbg", "--bg-fill", str(image_path)))

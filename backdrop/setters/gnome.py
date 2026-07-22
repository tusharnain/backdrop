"""GNOME / Cinnamon / MATE setter via ``gsettings``.

GNOME 42+ needs both ``picture-uri`` and ``picture-uri-dark`` set so the
wallpaper does not flip when the user toggles light/dark mode.
"""

from __future__ import annotations

from pathlib import Path

from backdrop.setters.base import BaseWallpaperSetter


class GnomeSetter(BaseWallpaperSetter):
    """Set the wallpaper on GTK-based desktops using ``gsettings``."""

    name = "gnome"
    required_binaries = ("gsettings",)

    _SCHEMA = "org.gnome.desktop.background"
    _KEYS = ("picture-uri", "picture-uri-dark")

    def _apply(self, image_path: Path) -> None:
        uri = image_path.as_uri()
        for key in self._KEYS:
            self._run(("gsettings", "set", self._SCHEMA, key, uri))

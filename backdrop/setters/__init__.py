"""Wallpaper setters — one per desktop environment.

Selecting the right setter is a two-step process:

1. :class:`DesktopEnvDetector` inspects the environment.
2. :func:`create_setter` returns the matching :class:`BaseWallpaperSetter`.

Add a new DE by dropping a module in this package and registering it in
:data:`_REGISTRY` below. No other file needs to change.
"""

from __future__ import annotations

from backdrop.core.enums import DesktopEnvironment
from backdrop.exceptions import UnsupportedDesktopError
from backdrop.setters.base import BaseWallpaperSetter
from backdrop.setters.detector import DesktopEnvDetector
from backdrop.setters.generic import FehSetter
from backdrop.setters.gnome import GnomeSetter
from backdrop.setters.kde import KdeSetter
from backdrop.setters.sway import SwaySetter
from backdrop.setters.xfce import XfceSetter

_REGISTRY: dict[DesktopEnvironment, type[BaseWallpaperSetter]] = {
    DesktopEnvironment.GNOME: GnomeSetter,
    DesktopEnvironment.CINNAMON: GnomeSetter,
    DesktopEnvironment.MATE: GnomeSetter,
    DesktopEnvironment.KDE: KdeSetter,
    DesktopEnvironment.XFCE: XfceSetter,
    DesktopEnvironment.SWAY: SwaySetter,
}


def create_setter(desktop: DesktopEnvironment | None = None) -> BaseWallpaperSetter:
    """Return a setter appropriate for the current or supplied desktop.

    Falls back to :class:`FehSetter` when the desktop is unknown or has no
    dedicated implementation.
    """
    resolved = desktop or DesktopEnvDetector().detect()
    setter_cls = _REGISTRY.get(resolved)
    if setter_cls is None:
        if FehSetter.is_available():
            return FehSetter()
        raise UnsupportedDesktopError(
            f"No setter for {resolved.value!r} and 'feh' is not installed."
        )
    return setter_cls()


__all__ = [
    "BaseWallpaperSetter",
    "DesktopEnvDetector",
    "FehSetter",
    "GnomeSetter",
    "KdeSetter",
    "SwaySetter",
    "XfceSetter",
    "create_setter",
]

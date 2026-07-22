"""Detect the running desktop environment.

Detection is deliberately conservative — a wrong guess would set the
wallpaper via a mechanism that has no visible effect. We prefer to fall
back to :class:`~backdrop.setters.generic.FehSetter` when unsure.
"""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass

from backdrop.core.enums import DesktopEnvironment

log = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class DesktopEnvDetector:
    """Inspect environment variables to identify the running desktop."""

    def detect(self) -> DesktopEnvironment:
        """Return the best guess of the current desktop environment."""
        candidates = self._candidates_from_env()
        for candidate in candidates:
            match candidate:
                case "gnome" | "gnome-classic" | "gnome-xorg" | "unity" | "ubuntu":
                    return DesktopEnvironment.GNOME
                case "kde" | "plasma":
                    return DesktopEnvironment.KDE
                case "xfce":
                    return DesktopEnvironment.XFCE
                case "sway":
                    return DesktopEnvironment.SWAY
                case "x-cinnamon" | "cinnamon":
                    return DesktopEnvironment.CINNAMON
                case "mate":
                    return DesktopEnvironment.MATE

        log.warning("Unknown desktop environment (candidates=%s)", candidates)
        return DesktopEnvironment.UNKNOWN

    # ─── internals ───────────────────────────────────────────

    @staticmethod
    def _candidates_from_env() -> list[str]:
        """Ordered list of DE identifiers gleaned from the environment."""
        values: list[str] = []

        current = os.environ.get("XDG_CURRENT_DESKTOP", "")
        values.extend(part.strip().lower() for part in current.split(":") if part.strip())

        session = os.environ.get("XDG_SESSION_DESKTOP", "").strip().lower()
        if session:
            values.append(session)

        desktop_session = os.environ.get("DESKTOP_SESSION", "").strip().lower()
        if desktop_session:
            values.append(desktop_session)

        # Wayland compositor hint — Sway sets this.
        if os.environ.get("SWAYSOCK"):
            values.append("sway")

        return values

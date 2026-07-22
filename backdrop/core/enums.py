"""Enumerations used throughout the domain."""

from __future__ import annotations

from enum import StrEnum, auto


class OrderMode(StrEnum):
    """How the scheduler picks the next wallpaper from a source."""

    SEQUENTIAL = "sequential"
    RANDOM = "random"
    SHUFFLE = "shuffle"


class ProviderKind(StrEnum):
    """Identifier of an image source implementation."""

    LOCAL = "local"
    NASA_APOD = "nasa_apod"
    BING = "bing"
    UNSPLASH = "unsplash"
    REDDIT = "reddit"
    WIKIMEDIA = "wikimedia"


class DesktopEnvironment(StrEnum):
    """Detected desktop environment. Drives setter selection."""

    GNOME = "gnome"
    KDE = "kde"
    XFCE = "xfce"
    SWAY = "sway"
    CINNAMON = "cinnamon"
    MATE = "mate"
    UNKNOWN = "unknown"


class DaemonState(StrEnum):
    """Lifecycle state reported by the daemon over D-Bus."""

    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    ERROR = "error"


class ImageOrientation(StrEnum):
    """Coarse orientation of an image, useful for filtering."""

    LANDSCAPE = auto()
    PORTRAIT = auto()
    SQUARE = auto()

    @classmethod
    def from_dimensions(cls, width: int, height: int) -> ImageOrientation:
        """Classify by aspect ratio with a 5% tolerance around square."""
        if width <= 0 or height <= 0:
            return cls.SQUARE
        ratio = width / height
        if 0.95 <= ratio <= 1.05:
            return cls.SQUARE
        return cls.LANDSCAPE if ratio > 1 else cls.PORTRAIT

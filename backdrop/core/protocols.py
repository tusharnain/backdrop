"""Structural typing interfaces (PEP 544 Protocols).

Protocols describe *what an object can do* without demanding inheritance.
The daemon depends on these protocols so it can be tested against fakes
without touching the real filesystem, network, or D-Bus.
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Protocol, runtime_checkable

from backdrop.core.models import Wallpaper


@runtime_checkable
class ImageProvider(Protocol):
    """Anything that can produce wallpaper candidates on demand."""

    @property
    def name(self) -> str: ...

    async def fetch_next(self) -> Wallpaper:
        """Return the next wallpaper this provider wants to serve.

        :raises backdrop.exceptions.ProviderUnavailableError:
        :raises backdrop.exceptions.NoImagesAvailableError:
        """
        ...


@runtime_checkable
class WallpaperSetter(Protocol):
    """Anything that can apply an image as the current wallpaper."""

    @property
    def name(self) -> str: ...

    def apply(self, image_path: Path) -> None:
        """Apply the given image as the desktop wallpaper.

        :raises backdrop.exceptions.WallpaperApplyError:
        """
        ...


@runtime_checkable
class HistoryReader(Protocol):
    """Read-only view of wallpaper history for the GUI."""

    def list_recent(self, limit: int = 50) -> Sequence[Wallpaper]: ...

    def list_favorites(self) -> Sequence[Wallpaper]: ...

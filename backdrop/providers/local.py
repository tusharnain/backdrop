"""Local filesystem provider.

Scans one folder (optionally recursively) for images that match
:data:`backdrop.constants.IMAGE_EXTENSIONS` and hands them out on demand.
The scan runs in a worker thread so it never blocks the daemon's event
loop, no matter how many files sit under the folder.
"""

from __future__ import annotations

import asyncio
import logging
import random
from pathlib import Path

from backdrop.constants import IMAGE_EXTENSIONS
from backdrop.core.enums import ProviderKind
from backdrop.core.models import Wallpaper
from backdrop.exceptions import NoImagesAvailableError, ProviderUnavailableError
from backdrop.providers.base import BaseProvider

log = logging.getLogger(__name__)


class LocalFolderProvider(BaseProvider):
    """Serve wallpapers from a folder on disk."""

    kind = ProviderKind.LOCAL

    def __init__(self, *, folder_path: Path, recursive: bool = True) -> None:
        self._folder = folder_path.expanduser()
        self._recursive = recursive

    @property
    def name(self) -> str:
        return f"local:{self._folder}"

    async def fetch_next(self) -> Wallpaper:
        candidates = await asyncio.to_thread(self._scan)
        if not candidates:
            raise NoImagesAvailableError(f"No images in {self._folder}")
        chosen = random.choice(candidates)
        return self._build_wallpaper(path=chosen, display_name=chosen.name)

    async def list_all(self) -> list[Path]:
        """Return every image in the folder (for scheduling/history)."""
        return await asyncio.to_thread(self._scan)

    # ─── internals ───────────────────────────────────────────

    def _scan(self) -> list[Path]:
        if not self._folder.exists():
            raise ProviderUnavailableError(f"Folder missing: {self._folder}")

        iterator = self._folder.rglob("*") if self._recursive else self._folder.iterdir()
        return [
            entry
            for entry in iterator
            if entry.is_file() and entry.suffix.lower() in IMAGE_EXTENSIONS
        ]

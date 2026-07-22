"""Abstract base class for wallpaper setters.

Concrete setters subclass :class:`BaseWallpaperSetter` and implement
:meth:`_apply`. Common logic (validation, error wrapping, subprocess
convenience) lives in the base to keep concrete setters trivial.
"""

from __future__ import annotations

import logging
import shutil
import subprocess
from abc import ABC, abstractmethod
from collections.abc import Sequence
from pathlib import Path

from backdrop.exceptions import WallpaperApplyError

log = logging.getLogger(__name__)


class BaseWallpaperSetter(ABC):
    """Common behaviour for every desktop-specific setter."""

    #: Human-readable name shown in logs and the UI.
    name: str = "base"

    #: Executables that must resolve on ``$PATH`` for this setter to work.
    required_binaries: tuple[str, ...] = ()

    # ─── public API ──────────────────────────────────────────

    @classmethod
    def is_available(cls) -> bool:
        """Whether every required binary is present on ``$PATH``."""
        return all(shutil.which(binary) is not None for binary in cls.required_binaries)

    def apply(self, image_path: Path) -> None:
        """Validate the image and delegate to :meth:`_apply`."""
        resolved = image_path.expanduser().resolve()
        if not resolved.is_file():
            raise WallpaperApplyError(f"Image not found: {resolved}")
        log.info("[%s] applying wallpaper %s", self.name, resolved)
        try:
            self._apply(resolved)
        except WallpaperApplyError:
            raise
        except Exception as exc:  # pragma: no cover — defensive
            raise WallpaperApplyError(f"{self.name} setter failed: {exc}") from exc

    # ─── subclass contract ───────────────────────────────────

    @abstractmethod
    def _apply(self, image_path: Path) -> None:
        """Do the actual work of setting the wallpaper.

        The path passed in is guaranteed to exist and be absolute.
        """

    # ─── helpers for concrete setters ────────────────────────

    @staticmethod
    def _run(command: Sequence[str], *, timeout: float = 10.0) -> None:
        """Run a subprocess, raising :class:`WallpaperApplyError` on failure."""
        try:
            completed = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
        except (FileNotFoundError, subprocess.TimeoutExpired) as exc:
            raise WallpaperApplyError(f"Command {command[0]!r} failed: {exc}") from exc

        if completed.returncode != 0:
            raise WallpaperApplyError(
                f"{command[0]!r} exited {completed.returncode}: "
                f"{completed.stderr.strip() or completed.stdout.strip()}"
            )

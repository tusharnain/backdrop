"""Immutable domain models.

Models are frozen dataclasses so they can safely cross thread and process
boundaries (D-Bus, GLib main loop, worker threads). Mutation is done by
constructing a new instance via :py:meth:`dataclasses.replace`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from backdrop.core.enums import OrderMode, ProviderKind


# ─────────────────────────────────────────────────────────────
# Wallpaper — a concrete image ready to be applied
# ─────────────────────────────────────────────────────────────
@dataclass(frozen=True, slots=True)
class Wallpaper:
    """An image known to the system.

    Instances describe images that already exist on disk. The daemon
    creates them after a provider fetches or resolves an image.
    """

    path: Path
    source: ProviderKind
    display_name: str
    fetched_at: datetime
    is_favorite: bool = False
    width: int | None = None
    height: int | None = None
    source_url: str | None = None
    attribution: str | None = None


# ─────────────────────────────────────────────────────────────
# Sources — configured places wallpapers come from
# ─────────────────────────────────────────────────────────────
@dataclass(frozen=True, slots=True)
class LocalFolderSource:
    """A folder on disk to scan for wallpapers."""

    path: Path
    recursive: bool = True
    enabled: bool = True


@dataclass(frozen=True, slots=True)
class OnlineSource:
    """A configured Image-of-the-Day / online provider."""

    kind: ProviderKind
    enabled: bool = False
    api_key: str | None = None
    params: dict[str, str] = field(default_factory=dict)


Source = LocalFolderSource | OnlineSource


# ─────────────────────────────────────────────────────────────
# Scheduling
# ─────────────────────────────────────────────────────────────
@dataclass(frozen=True, slots=True)
class Schedule:
    """When and how the wallpaper rotates."""

    interval_seconds: int
    order_mode: OrderMode = OrderMode.RANDOM
    paused: bool = False


@dataclass(frozen=True, slots=True)
class SmartRules:
    """Conditions that suppress or trigger rotation."""

    pause_on_battery: bool = True
    pause_on_fullscreen: bool = False
    change_on_wake: bool = True


# ─────────────────────────────────────────────────────────────
# Multi-monitor
# ─────────────────────────────────────────────────────────────
@dataclass(frozen=True, slots=True)
class MonitorConfig:
    """Multi-monitor wallpaper strategy."""

    mode: str = "same"  # "same" | "different" | "span"

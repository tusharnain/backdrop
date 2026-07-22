"""In-memory representation of ``config.toml``.

Kept deliberately flat and dataclass-based (no pydantic) so mutations and
comparisons are cheap and the TOML round-trip stays predictable.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from backdrop.constants import DEFAULT_CACHE_MAX_MB, DEFAULT_HISTORY_LIMIT, DEFAULT_INTERVAL_SECONDS
from backdrop.core.enums import OrderMode, ProviderKind


@dataclass(slots=True)
class ScheduleConfig:
    """User-configurable schedule for wallpaper rotation."""

    interval_seconds: int = DEFAULT_INTERVAL_SECONDS
    order_mode: OrderMode = OrderMode.RANDOM
    paused: bool = False


@dataclass(slots=True)
class SmartRulesConfig:
    """Environmental rules that suppress or trigger rotation."""

    pause_on_battery: bool = True
    pause_on_fullscreen: bool = False
    change_on_wake: bool = True


@dataclass(slots=True)
class LocalFolderConfig:
    """A local folder configured as a wallpaper source."""

    path: Path
    recursive: bool = True
    enabled: bool = True


@dataclass(slots=True)
class ProviderConfig:
    """An online provider configured as a wallpaper source."""

    kind: ProviderKind
    enabled: bool = False
    api_key: str | None = None
    params: dict[str, str] = field(default_factory=dict)


@dataclass(slots=True)
class GeneralConfig:
    """App-wide preferences."""

    start_on_login: bool = True
    minimize_to_tray: bool = True
    show_change_notifications: bool = True


@dataclass(slots=True)
class StorageConfig:
    """Cache and history limits."""

    history_limit: int = DEFAULT_HISTORY_LIMIT
    cache_max_mb: int = DEFAULT_CACHE_MAX_MB


@dataclass(slots=True)
class DisplayConfig:
    """Multi-monitor behaviour."""

    mode: str = "same"  # "same" | "different" | "span"


@dataclass(slots=True)
class Config:
    """Full user configuration — the root object persisted to TOML."""

    schema_version: int = 1
    general: GeneralConfig = field(default_factory=GeneralConfig)
    schedule: ScheduleConfig = field(default_factory=ScheduleConfig)
    smart_rules: SmartRulesConfig = field(default_factory=SmartRulesConfig)
    display: DisplayConfig = field(default_factory=DisplayConfig)
    storage: StorageConfig = field(default_factory=StorageConfig)
    folders: list[LocalFolderConfig] = field(default_factory=list)
    providers: list[ProviderConfig] = field(
        default_factory=lambda: [ProviderConfig(kind=kind) for kind in ProviderKind if kind is not ProviderKind.LOCAL]
    )

"""Configuration subsystem — TOML on disk, dataclass in memory.

Public API:

* :class:`Config`           — the in-memory shape of ``config.toml``.
* :class:`ConfigLoader`     — load / save / migrate / defaults.
* :func:`get_config_paths`  — XDG-compliant paths for config, cache, data.
"""

from __future__ import annotations

from backdrop.config.loader import ConfigLoader
from backdrop.config.paths import BackdropPaths, get_config_paths
from backdrop.config.schema import (
    Config,
    ProviderConfig,
    ScheduleConfig,
    SmartRulesConfig,
)

__all__ = [
    "BackdropPaths",
    "Config",
    "ConfigLoader",
    "ProviderConfig",
    "ScheduleConfig",
    "SmartRulesConfig",
    "get_config_paths",
]

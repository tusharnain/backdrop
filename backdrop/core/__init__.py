"""Core domain layer — pure data structures and interface definitions.

Nothing in this sub-package may import from :mod:`backdrop.daemon`,
:mod:`backdrop.gui`, :mod:`backdrop.ipc`, or perform any I/O. It is the
zero-dependency heart of the app, safe to consume from anywhere.
"""

from __future__ import annotations

from backdrop.core.enums import (
    DaemonState,
    DesktopEnvironment,
    ImageOrientation,
    OrderMode,
    ProviderKind,
)
from backdrop.core.models import (
    LocalFolderSource,
    MonitorConfig,
    OnlineSource,
    Schedule,
    SmartRules,
    Source,
    Wallpaper,
)
from backdrop.core.protocols import HistoryReader, ImageProvider, WallpaperSetter

__all__ = [
    # enums
    "DaemonState",
    "DesktopEnvironment",
    "ImageOrientation",
    "OrderMode",
    "ProviderKind",
    # models
    "LocalFolderSource",
    "MonitorConfig",
    "OnlineSource",
    "Schedule",
    "SmartRules",
    "Source",
    "Wallpaper",
    # protocols
    "HistoryReader",
    "ImageProvider",
    "WallpaperSetter",
]

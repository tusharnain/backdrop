"""Application-wide constants.

Values here are static across the app's lifetime. Anything that depends on
user preference belongs in the config subsystem, not here.
"""

from __future__ import annotations

from typing import Final

# ─────────────────────────────────────────────────────────────
# Identity
# ─────────────────────────────────────────────────────────────
APP_ID: Final[str] = "io.github.backdrop"
APP_NAME: Final[str] = "Backdrop"
APP_SUMMARY: Final[str] = "Modern wallpaper manager for Linux"

# ─────────────────────────────────────────────────────────────
# D-Bus
# ─────────────────────────────────────────────────────────────
DBUS_SERVICE_NAME: Final[str] = "io.github.backdrop.Daemon"
DBUS_OBJECT_PATH: Final[str] = "/io/github/backdrop/Daemon"

# ─────────────────────────────────────────────────────────────
# Filesystem — XDG paths resolved at runtime via config.paths
# ─────────────────────────────────────────────────────────────
CONFIG_FILE_NAME: Final[str] = "config.toml"
HISTORY_DB_NAME: Final[str] = "history.sqlite"
CACHE_DIR_NAME: Final[str] = "downloads"

# ─────────────────────────────────────────────────────────────
# Defaults
# ─────────────────────────────────────────────────────────────
DEFAULT_INTERVAL_SECONDS: Final[int] = 1800  # 30 minutes
MIN_INTERVAL_SECONDS: Final[int] = 60
MAX_INTERVAL_SECONDS: Final[int] = 86_400  # 24 hours
DEFAULT_HISTORY_LIMIT: Final[int] = 500
DEFAULT_CACHE_MAX_MB: Final[int] = 500

# ─────────────────────────────────────────────────────────────
# Supported image formats (case-insensitive extensions)
# ─────────────────────────────────────────────────────────────
IMAGE_EXTENSIONS: Final[frozenset[str]] = frozenset(
    {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff", ".tif"}
)

# ─────────────────────────────────────────────────────────────
# HTTP client
# ─────────────────────────────────────────────────────────────
HTTP_TIMEOUT_SECONDS: Final[float] = 30.0
HTTP_USER_AGENT: Final[str] = f"Backdrop/{APP_NAME} (+https://github.com/backdrop-app/backdrop)"

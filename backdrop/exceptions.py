"""Exception hierarchy for Backdrop.

Every custom exception inherits from :class:`BackdropError` so callers can
catch the whole family with a single ``except`` clause.
"""

from __future__ import annotations


class BackdropError(Exception):
    """Root of the Backdrop exception hierarchy."""


# ─────────────────────────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────────────────────────
class ConfigError(BackdropError):
    """Raised when the config file cannot be read, parsed, or validated."""


class ConfigNotFoundError(ConfigError):
    """Raised when the config file does not exist and cannot be created."""


class ConfigValidationError(ConfigError):
    """Raised when the config file is syntactically valid but semantically wrong."""


# ─────────────────────────────────────────────────────────────
# Providers
# ─────────────────────────────────────────────────────────────
class ProviderError(BackdropError):
    """Base class for all provider-side failures."""


class ProviderUnavailableError(ProviderError):
    """Raised when an image source is temporarily unreachable."""


class ProviderAuthError(ProviderError):
    """Raised when a provider rejects credentials (API key etc.)."""


class NoImagesAvailableError(ProviderError):
    """Raised when a provider yields no candidate images."""


# ─────────────────────────────────────────────────────────────
# Wallpaper setters
# ─────────────────────────────────────────────────────────────
class SetterError(BackdropError):
    """Base class for wallpaper-setter failures."""


class UnsupportedDesktopError(SetterError):
    """Raised when no setter matches the running desktop environment."""


class WallpaperApplyError(SetterError):
    """Raised when the setter command fails to apply an image."""


# ─────────────────────────────────────────────────────────────
# IPC / DBus
# ─────────────────────────────────────────────────────────────
class IPCError(BackdropError):
    """Base class for IPC (D-Bus) failures."""


class DaemonUnreachableError(IPCError):
    """Raised when the daemon's D-Bus service cannot be contacted."""

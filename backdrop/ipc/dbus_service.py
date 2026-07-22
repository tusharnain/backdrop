"""D-Bus service exposed by the running daemon.

Interface — ``io.github.backdrop.Daemon`` at ``/io/github/backdrop/Daemon``:

Methods
    Next()            → apply the next wallpaper immediately.
    Pause()           → stop the scheduler.
    Resume()          → restart the scheduler.
    ReloadConfig()    → re-read ~/.config/backdrop/config.toml.
    Quit()            → shut the daemon down cleanly.
    GetCurrent()      → return the current wallpaper as a dict-of-strings.
    GetState()        → return the DaemonState value.

Signals
    WallpaperChanged(path, source, display_name)
    StateChanged(state)
"""

from __future__ import annotations

import asyncio
import logging

from dasbus.connection import SessionMessageBus
from dasbus.server.interface import dbus_interface
from dasbus.server.property import emits_properties_changed
from dasbus.typing import Bool, Str, Structure

from backdrop.constants import DBUS_OBJECT_PATH, DBUS_SERVICE_NAME
from backdrop.core.enums import DaemonState
from backdrop.core.models import Wallpaper
from backdrop.daemon.service import BackdropDaemon

log = logging.getLogger(__name__)

_INTERFACE = "io.github.backdrop.Daemon"


@dbus_interface(_INTERFACE)
class BackdropDBusService:
    """Thin adapter mapping D-Bus calls to :class:`BackdropDaemon` methods."""

    def __init__(self, daemon: BackdropDaemon, stop_event: asyncio.Event) -> None:
        self._daemon = daemon
        self._stop = stop_event

    # ─── methods ─────────────────────────────────────────────

    def Next(self) -> Bool:  # noqa: N802 — D-Bus PascalCase
        asyncio.create_task(self._daemon.next_wallpaper())
        return True

    def Pause(self) -> Bool:  # noqa: N802
        self._daemon.pause()
        return True

    def Resume(self) -> Bool:  # noqa: N802
        self._daemon.resume()
        return True

    @emits_properties_changed
    def ReloadConfig(self) -> Bool:  # noqa: N802
        self._daemon.reload_config()
        return True

    def Quit(self) -> Bool:  # noqa: N802
        self._stop.set()
        return True

    def GetCurrent(self) -> Structure:  # noqa: N802
        return _wallpaper_to_struct(self._daemon.current)

    def GetState(self) -> Str:  # noqa: N802
        return self._daemon.state.value


# ─────────────────────────────────────────────────────────────
# Serve loop
# ─────────────────────────────────────────────────────────────
async def serve_dbus(daemon: BackdropDaemon, stop_event: asyncio.Event) -> None:
    """Publish the service on the session bus and hold it until ``stop_event``."""
    bus = SessionMessageBus()
    service = BackdropDBusService(daemon, stop_event)
    bus.publish_object(DBUS_OBJECT_PATH, service)
    bus.register_service(DBUS_SERVICE_NAME)
    log.info("D-Bus service registered: %s", DBUS_SERVICE_NAME)
    try:
        await stop_event.wait()
    finally:
        bus.disconnect()
        log.info("D-Bus service released")


# ─────────────────────────────────────────────────────────────
# Marshaling
# ─────────────────────────────────────────────────────────────
def _wallpaper_to_struct(wallpaper: Wallpaper | None) -> dict[str, str]:
    if wallpaper is None:
        return {
            "path": "",
            "source": "",
            "display_name": "",
            "source_url": "",
            "attribution": "",
        }
    return {
        "path": str(wallpaper.path),
        "source": wallpaper.source.value,
        "display_name": wallpaper.display_name,
        "source_url": wallpaper.source_url or "",
        "attribution": wallpaper.attribution or "",
    }


__all__ = ["BackdropDBusService", "serve_dbus", "DaemonState"]

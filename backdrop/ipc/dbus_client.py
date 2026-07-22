"""Client wrapper the GUI and CLI use to talk to the daemon.

Never imports :class:`BackdropDaemon` — the whole point of D-Bus is to
keep the two processes independent.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from dasbus.connection import SessionMessageBus
from dasbus.error import DBusError

from backdrop.constants import DBUS_OBJECT_PATH, DBUS_SERVICE_NAME
from backdrop.exceptions import DaemonUnreachableError

log = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class CurrentWallpaperInfo:
    """Client-side, D-Bus-friendly view of the current wallpaper."""

    path: str
    source: str
    display_name: str
    source_url: str
    attribution: str

    @property
    def is_set(self) -> bool:
        return bool(self.path)


class BackdropDBusClient:
    """RPC client. Lazily connects on first call so import is cheap."""

    def __init__(self) -> None:
        self._proxy = None
        self._bus = SessionMessageBus()

    # ─── connection ──────────────────────────────────────────

    def _ensure_proxy(self):  # type: ignore[no-untyped-def]
        if self._proxy is not None:
            return self._proxy
        try:
            self._proxy = self._bus.get_proxy(DBUS_SERVICE_NAME, DBUS_OBJECT_PATH)
        except DBusError as exc:
            raise DaemonUnreachableError(
                "Backdrop daemon is not running. Start it with `backdrop-daemon`."
            ) from exc
        return self._proxy

    # ─── methods ─────────────────────────────────────────────

    def next(self) -> bool:
        return bool(self._call("Next"))

    def pause(self) -> bool:
        return bool(self._call("Pause"))

    def resume(self) -> bool:
        return bool(self._call("Resume"))

    def reload_config(self) -> bool:
        return bool(self._call("ReloadConfig"))

    def quit(self) -> bool:
        return bool(self._call("Quit"))

    def get_state(self) -> str:
        return str(self._call("GetState"))

    def get_current(self) -> CurrentWallpaperInfo:
        payload = self._call("GetCurrent") or {}
        return CurrentWallpaperInfo(
            path=str(payload.get("path", "")),
            source=str(payload.get("source", "")),
            display_name=str(payload.get("display_name", "")),
            source_url=str(payload.get("source_url", "")),
            attribution=str(payload.get("attribution", "")),
        )

    # ─── helpers ─────────────────────────────────────────────

    def _call(self, method: str):  # type: ignore[no-untyped-def]
        proxy = self._ensure_proxy()
        try:
            return getattr(proxy, method)()
        except DBusError as exc:
            raise DaemonUnreachableError(f"D-Bus call {method}() failed: {exc}") from exc

"""The Backdrop background service — orchestrates providers, scheduler, setter, history.

This is the "brain" of the app. It:

* Loads the user's config.
* Instantiates the active providers (local + online).
* Detects the desktop environment and instantiates the matching setter.
* Kicks off the scheduler.
* Exposes its state / commands over D-Bus.

Entry point ``main()`` runs the daemon under an asyncio event loop and
integrates with GLib so the D-Bus service can share the loop.
"""

from __future__ import annotations

import asyncio
import logging
import random
import signal
from collections.abc import Sequence
from typing import cast

import httpx

from backdrop.config import Config, ConfigLoader
from backdrop.config.schema import LocalFolderConfig, ProviderConfig
from backdrop.constants import DBUS_OBJECT_PATH, DBUS_SERVICE_NAME, HTTP_TIMEOUT_SECONDS, HTTP_USER_AGENT
from backdrop.core.enums import DaemonState
from backdrop.core.models import Wallpaper
from backdrop.daemon.history import HistoryStore
from backdrop.daemon.scheduler import WallpaperScheduler
from backdrop.exceptions import BackdropError, ProviderError
from backdrop.logging_config import configure_logging
from backdrop.providers.base import BaseProvider
from backdrop.providers.registry import create_local_provider, create_provider
from backdrop.setters import create_setter
from backdrop.setters.base import BaseWallpaperSetter

log = logging.getLogger(__name__)


class BackdropDaemon:
    """Top-level orchestrator for the running background service."""

    def __init__(self, *, loader: ConfigLoader | None = None) -> None:
        self._loader = loader or ConfigLoader()
        self._config: Config = self._loader.load()
        self._paths = self._loader.paths
        self._state: DaemonState = DaemonState.IDLE
        self._current: Wallpaper | None = None

        self._http = httpx.AsyncClient(
            timeout=HTTP_TIMEOUT_SECONDS,
            http2=True,
            follow_redirects=True,
            headers={"User-Agent": HTTP_USER_AGENT},
        )
        self._history = HistoryStore(self._paths.history_db)
        self._setter: BaseWallpaperSetter = create_setter()
        self._providers: list[BaseProvider] = self._build_providers(
            self._config.folders, self._config.providers
        )
        self._scheduler = WallpaperScheduler(
            on_tick=self._tick,
            interval_seconds=self._config.schedule.interval_seconds,
        )

    # ─── public API (used by IPC layer) ──────────────────────

    @property
    def state(self) -> DaemonState:
        return self._state

    @property
    def current(self) -> Wallpaper | None:
        return self._current

    @property
    def history(self) -> HistoryStore:
        return self._history

    async def start(self) -> None:
        if not self._providers:
            log.warning("No providers configured — daemon is idle.")
            self._state = DaemonState.IDLE
            return

        self._scheduler.start()
        if self._config.schedule.paused:
            self._scheduler.pause()
            self._state = DaemonState.PAUSED
        else:
            self._state = DaemonState.RUNNING
            await self._tick()

    async def stop(self) -> None:
        self._scheduler.shutdown()
        for provider in self._providers:
            await provider.aclose()
        await self._http.aclose()
        self._state = DaemonState.IDLE

    async def next_wallpaper(self) -> Wallpaper | None:
        """Immediately advance to a new wallpaper."""
        return await self._tick()

    def pause(self) -> None:
        self._scheduler.pause()
        self._state = DaemonState.PAUSED

    def resume(self) -> None:
        self._scheduler.resume()
        self._state = DaemonState.RUNNING

    def reload_config(self) -> None:
        """Reload from disk and reapply live settings."""
        self._config = self._loader.load()
        self._scheduler.reschedule(self._config.schedule.interval_seconds)
        # Rebuild providers because folders / API keys / enabled flags may have changed.
        for provider in self._providers:
            asyncio.create_task(provider.aclose())
        self._providers = self._build_providers(self._config.folders, self._config.providers)

    # ─── one scheduler tick ──────────────────────────────────

    async def _tick(self) -> Wallpaper | None:
        provider = self._pick_provider()
        if provider is None:
            log.warning("No active providers — skipping tick.")
            return None

        try:
            wallpaper = await provider.fetch_next()
        except ProviderError as exc:
            log.warning("Provider %s failed: %s", provider.name, exc)
            self._state = DaemonState.ERROR
            return None

        try:
            self._setter.apply(wallpaper.path)
        except BackdropError as exc:
            log.error("Failed to apply wallpaper: %s", exc)
            self._state = DaemonState.ERROR
            return None

        self._current = wallpaper
        self._history.record(wallpaper)
        self._history.prune(self._config.storage.history_limit)
        self._state = DaemonState.RUNNING
        log.info("applied [%s] %s", wallpaper.source.value, wallpaper.display_name)
        return wallpaper

    # ─── wiring ──────────────────────────────────────────────

    def _pick_provider(self) -> BaseProvider | None:
        if not self._providers:
            return None
        return random.choice(self._providers)

    def _build_providers(
        self,
        folders: Sequence[LocalFolderConfig],
        online: Sequence[ProviderConfig],
    ) -> list[BaseProvider]:
        providers: list[BaseProvider] = [
            create_local_provider(folder) for folder in folders if folder.enabled
        ]
        for entry in online:
            if not entry.enabled:
                continue
            providers.append(
                create_provider(
                    entry,
                    download_dir=self._paths.downloads_dir,
                    http_client=self._http,
                )
            )
        return cast(list[BaseProvider], providers)


# ─────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────
def main() -> int:
    """Run the daemon under an asyncio event loop."""
    from backdrop.ipc.dbus_service import serve_dbus  # local import to avoid GI at import time

    configure_logging()
    log.info("starting Backdrop daemon; D-Bus=%s %s", DBUS_SERVICE_NAME, DBUS_OBJECT_PATH)

    async def _run() -> None:
        daemon = BackdropDaemon()
        stop_event = asyncio.Event()

        loop = asyncio.get_running_loop()
        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(sig, stop_event.set)

        await daemon.start()
        dbus_task = asyncio.create_task(serve_dbus(daemon, stop_event))
        try:
            await stop_event.wait()
        finally:
            dbus_task.cancel()
            await daemon.stop()

    try:
        asyncio.run(_run())
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

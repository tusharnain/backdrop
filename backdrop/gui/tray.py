"""System tray icon.

We prefer AyatanaAppIndicator3 → AppIndicator3 → no tray (log warning).
The tray runs in the same process as the GUI, not the daemon.
"""

from __future__ import annotations

import logging
from collections.abc import Callable

import gi

from backdrop.constants import APP_ID, APP_NAME

log = logging.getLogger(__name__)


class TrayIcon:
    """Small wrapper hiding the AppIndicator vs AyatanaAppIndicator split."""

    def __init__(
        self,
        *,
        on_open: Callable[[], None],
        on_next: Callable[[], None],
        on_pause: Callable[[], None],
        on_quit: Callable[[], None],
    ) -> None:
        self._on_open = on_open
        self._on_next = on_next
        self._on_pause = on_pause
        self._on_quit = on_quit
        self._indicator = None
        self._build()

    def _build(self) -> None:
        try:
            gi.require_version("AyatanaAppIndicator3", "0.1")
            from gi.repository import AyatanaAppIndicator3 as AppIndicator  # type: ignore[import-not-found]
        except (ValueError, ImportError):
            try:
                gi.require_version("AppIndicator3", "0.1")
                from gi.repository import AppIndicator3 as AppIndicator  # type: ignore[import-not-found,no-redef]
            except (ValueError, ImportError):
                log.warning("No AppIndicator implementation available — tray disabled.")
                return

        from gi.repository import Gtk

        indicator = AppIndicator.Indicator.new(
            APP_ID,
            "image-x-generic-symbolic",
            AppIndicator.IndicatorCategory.APPLICATION_STATUS,
        )
        indicator.set_status(AppIndicator.IndicatorStatus.ACTIVE)
        indicator.set_title(APP_NAME)

        menu = Gtk.Menu()

        for label, handler in (
            ("Next Wallpaper", self._on_next),
            ("Pause", self._on_pause),
            (None, None),
            (f"Open {APP_NAME}", self._on_open),
            (None, None),
            ("Quit", self._on_quit),
        ):
            if label is None:
                menu.append(Gtk.SeparatorMenuItem())
                continue
            item = Gtk.MenuItem(label=label)
            if handler is not None:
                item.connect("activate", lambda _mi, cb=handler: cb())
            menu.append(item)

        menu.show_all()
        indicator.set_menu(menu)
        self._indicator = indicator

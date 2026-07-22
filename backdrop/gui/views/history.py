"""History view — grid of recent and favorite wallpapers."""

from __future__ import annotations

import logging

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gtk  # noqa: E402

from backdrop.config import ConfigLoader
from backdrop.daemon.history import HistoryStore
from backdrop.gui.widgets.thumbnail_grid import ThumbnailGrid
from backdrop.ipc.dbus_client import BackdropDBusClient

log = logging.getLogger(__name__)


class HistoryView(Gtk.Box):
    """Toolbar filter + thumbnail grid."""

    def __init__(self, *, client: BackdropDBusClient) -> None:
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self._client = client
        loader = ConfigLoader()
        self._history = HistoryStore(loader.paths.history_db)

        self._grid = ThumbnailGrid()

        filters = self._build_filter_bar()
        self.append(filters)
        self.append(self._grid)

        self._show_all()

    # ─── filter bar ──────────────────────────────────────────

    def _build_filter_bar(self) -> Gtk.Widget:
        bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6, halign=Gtk.Align.CENTER)
        bar.set_margin_top(12)

        for label, callback in (
            ("All", self._show_all),
            ("Favorites", self._show_favorites),
        ):
            button = Gtk.ToggleButton(label=label)
            button.add_css_class("pill")
            button.connect("clicked", lambda _b, cb=callback: cb())
            bar.append(button)

        return bar

    # ─── loaders ─────────────────────────────────────────────

    def _show_all(self) -> None:
        rows = self._history.list_recent(limit=100)
        self._grid.set_items([row.path for row in rows])

    def _show_favorites(self) -> None:
        rows = self._history.list_favorites()
        self._grid.set_items([row.path for row in rows])

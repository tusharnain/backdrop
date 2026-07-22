"""A responsive FlowBox that shows wallpaper thumbnails."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")

from gi.repository import GdkPixbuf, GLib, Gtk  # noqa: E402

_THUMBNAIL_SIZE = 220


class ThumbnailGrid(Gtk.ScrolledWindow):
    """Scrollable, responsive grid of clickable thumbnails."""

    def __init__(self, on_activate: Callable[[Path], None] | None = None) -> None:
        super().__init__()
        self.set_hexpand(True)
        self.set_vexpand(True)

        self._on_activate = on_activate
        self._flow = Gtk.FlowBox()
        self._flow.set_valign(Gtk.Align.START)
        self._flow.set_max_children_per_line(6)
        self._flow.set_min_children_per_line(2)
        self._flow.set_selection_mode(Gtk.SelectionMode.NONE)
        self._flow.set_column_spacing(12)
        self._flow.set_row_spacing(12)
        self._flow.set_margin_top(12)
        self._flow.set_margin_bottom(12)
        self._flow.set_margin_start(12)
        self._flow.set_margin_end(12)

        self.set_child(self._flow)

    # ─── public API ──────────────────────────────────────────

    def set_items(self, paths: Iterable[Path]) -> None:
        child = self._flow.get_first_child()
        while child is not None:
            self._flow.remove(child)
            child = self._flow.get_first_child()

        for path in paths:
            self._flow.append(self._build_tile(path))

    # ─── internals ───────────────────────────────────────────

    def _build_tile(self, path: Path) -> Gtk.Widget:
        picture = Gtk.Picture()
        picture.set_size_request(_THUMBNAIL_SIZE, _THUMBNAIL_SIZE)
        picture.set_content_fit(Gtk.ContentFit.COVER)
        picture.set_can_shrink(True)
        picture.add_css_class("thumbnail")

        GLib.idle_add(_load_pixbuf_into_picture, picture, str(path))

        button = Gtk.Button()
        button.set_child(picture)
        button.add_css_class("flat")
        button.set_tooltip_text(path.name)
        if self._on_activate is not None:
            button.connect("clicked", lambda _b, p=path: self._on_activate(p))  # type: ignore[misc]
        return button


def _load_pixbuf_into_picture(picture: Gtk.Picture, path: str) -> bool:
    try:
        pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(
            path,
            _THUMBNAIL_SIZE * 2,
            _THUMBNAIL_SIZE * 2,
            True,
        )
        picture.set_pixbuf(pixbuf)
    except Exception:  # noqa: BLE001 — best-effort thumbnail
        picture.set_paintable(None)
    return False  # GLib.idle_add — run once

"""Large card that shows the current wallpaper preview and metadata."""

from __future__ import annotations

from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, GdkPixbuf, Gtk  # noqa: E402


class WallpaperCard(Gtk.Box):
    """A rounded card with a Picture, title, and source badge."""

    def __init__(self) -> None:
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.add_css_class("card")
        self.set_hexpand(True)
        self.set_vexpand(True)

        self._picture = Gtk.Picture()
        self._picture.set_can_shrink(True)
        self._picture.set_content_fit(Gtk.ContentFit.COVER)
        self._picture.set_size_request(-1, 320)
        self._picture.add_css_class("wallpaper-preview")

        self._title_label = Gtk.Label(xalign=0)
        self._title_label.add_css_class("title-2")
        self._title_label.set_ellipsize(3)  # PANGO_ELLIPSIZE_END

        self._badge = Gtk.Label(xalign=0)
        self._badge.add_css_class("dim-label")
        self._badge.add_css_class("caption")

        self._attribution = Gtk.Label(xalign=0)
        self._attribution.add_css_class("dim-label")
        self._attribution.add_css_class("caption")
        self._attribution.set_ellipsize(3)

        metadata_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        metadata_box.set_margin_start(12)
        metadata_box.set_margin_end(12)
        metadata_box.set_margin_bottom(12)
        metadata_box.append(self._title_label)
        metadata_box.append(self._badge)
        metadata_box.append(self._attribution)

        self.append(self._picture)
        self.append(metadata_box)

    # ─── public API ──────────────────────────────────────────

    def show_placeholder(self, message: str = "No wallpaper set yet") -> None:
        self._picture.set_paintable(None)
        self._title_label.set_label(message)
        self._badge.set_label("")
        self._attribution.set_label("")

    def show_wallpaper(
        self,
        *,
        path: Path | str,
        title: str,
        source: str,
        attribution: str | None = None,
    ) -> None:
        try:
            pixbuf = GdkPixbuf.Pixbuf.new_from_file(str(path))
            self._picture.set_pixbuf(pixbuf)
        except Exception:  # noqa: BLE001 — bad file → placeholder
            self._picture.set_paintable(None)

        self._title_label.set_label(title or "Unknown")
        self._badge.set_label(source.upper() if source else "")
        self._attribution.set_label(attribution or "")

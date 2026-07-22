"""General settings view (App-wide preferences)."""

from __future__ import annotations

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gtk  # noqa: E402

from backdrop.config import ConfigLoader
from backdrop.constants import APP_NAME


class SettingsView(Gtk.Box):
    """Simple preferences page — no separate window."""

    def __init__(self) -> None:
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self._loader = ConfigLoader()
        self._config = self._loader.load()

        clamp = Adw.Clamp(maximum_size=800)
        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=24)
        content.set_margin_top(24)
        content.set_margin_bottom(24)
        content.set_margin_start(12)
        content.set_margin_end(12)

        content.append(self._build_general_group())
        content.append(self._build_display_group())
        content.append(self._build_storage_group())
        content.append(self._build_about_group())

        clamp.set_child(content)
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_child(clamp)
        scrolled.set_vexpand(True)
        self.append(scrolled)

    # ─── general ─────────────────────────────────────────────

    def _build_general_group(self) -> Gtk.Widget:
        group = Adw.PreferencesGroup(title="General")
        for title, field in (
            ("Start Backdrop on login", "start_on_login"),
            ("Minimize to tray on close", "minimize_to_tray"),
            ("Show notification on wallpaper change", "show_change_notifications"),
        ):
            row = Adw.SwitchRow(title=title)
            row.set_active(getattr(self._config.general, field))
            row.connect(
                "notify::active",
                lambda r, _p, key=field: self._on_general_changed(key, r.get_active()),
            )
            group.add(row)
        return group

    def _on_general_changed(self, field: str, value: bool) -> None:
        setattr(self._config.general, field, value)
        self._loader.save(self._config)

    # ─── display ─────────────────────────────────────────────

    def _build_display_group(self) -> Gtk.Widget:
        group = Adw.PreferencesGroup(
            title="Display",
            description="How wallpapers are shown across monitors.",
        )
        row = Adw.ComboRow(title="Multi-monitor mode")
        options = ("same", "different", "span")
        row.set_model(Gtk.StringList.new(["Same on all", "Different per monitor", "Span all"]))
        row.set_selected(options.index(self._config.display.mode))
        row.connect(
            "notify::selected",
            lambda r, _p: self._on_display_changed(options[r.get_selected()]),
        )
        group.add(row)
        return group

    def _on_display_changed(self, mode: str) -> None:
        self._config.display.mode = mode
        self._loader.save(self._config)

    # ─── storage ─────────────────────────────────────────────

    def _build_storage_group(self) -> Gtk.Widget:
        group = Adw.PreferencesGroup(title="Storage")

        history_row = Adw.SpinRow.new_with_range(50, 5000, 50)
        history_row.set_title("History size")
        history_row.set_subtitle("Number of wallpapers to remember")
        history_row.set_value(self._config.storage.history_limit)
        history_row.connect("changed", lambda r: self._on_history_limit_changed(int(r.get_value())))
        group.add(history_row)

        cache_row = Adw.SpinRow.new_with_range(100, 10_000, 100)
        cache_row.set_title("Download cache (MB)")
        cache_row.set_value(self._config.storage.cache_max_mb)
        cache_row.connect("changed", lambda r: self._on_cache_size_changed(int(r.get_value())))
        group.add(cache_row)

        return group

    def _on_history_limit_changed(self, value: int) -> None:
        self._config.storage.history_limit = value
        self._loader.save(self._config)

    def _on_cache_size_changed(self, value: int) -> None:
        self._config.storage.cache_max_mb = value
        self._loader.save(self._config)

    # ─── about ───────────────────────────────────────────────

    def _build_about_group(self) -> Gtk.Widget:
        group = Adw.PreferencesGroup(title="About")
        row = Adw.ActionRow(title=APP_NAME, subtitle="Version 0.1.0 · GPL-3.0-or-later")
        group.add(row)
        return group

"""Schedule view — interval, order, and smart rules."""

from __future__ import annotations

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gtk  # noqa: E402

from backdrop.config import ConfigLoader
from backdrop.core.enums import OrderMode

# label → seconds
_INTERVAL_PRESETS: tuple[tuple[str, int], ...] = (
    ("5 min", 300),
    ("15 min", 900),
    ("30 min", 1800),
    ("1 hour", 3600),
    ("3 hours", 10_800),
    ("Daily", 86_400),
)


class ScheduleView(Gtk.Box):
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

        content.append(self._build_interval_group())
        content.append(self._build_order_group())
        content.append(self._build_rules_group())

        clamp.set_child(content)
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_child(clamp)
        scrolled.set_vexpand(True)
        self.append(scrolled)

    # ─── interval group ──────────────────────────────────────

    def _build_interval_group(self) -> Gtk.Widget:
        group = Adw.PreferencesGroup(title="Change Interval")

        row = Adw.ComboRow(title="Rotate every")
        model = Gtk.StringList.new([label for label, _s in _INTERVAL_PRESETS])
        row.set_model(model)
        current = self._config.schedule.interval_seconds
        selected = next(
            (i for i, (_l, seconds) in enumerate(_INTERVAL_PRESETS) if seconds == current), 2
        )
        row.set_selected(selected)
        row.connect("notify::selected", self._on_interval_changed)
        group.add(row)
        return group

    def _on_interval_changed(self, row: Adw.ComboRow, _pspec) -> None:  # type: ignore[no-untyped-def]
        index = row.get_selected()
        if index >= len(_INTERVAL_PRESETS):
            return
        _label, seconds = _INTERVAL_PRESETS[index]
        self._config.schedule.interval_seconds = seconds
        self._loader.save(self._config)

    # ─── order group ─────────────────────────────────────────

    def _build_order_group(self) -> Gtk.Widget:
        group = Adw.PreferencesGroup(title="Order")

        row = Adw.ComboRow(title="Selection order")
        modes = list(OrderMode)
        labels = ["Sequential", "Random", "Shuffle"]
        row.set_model(Gtk.StringList.new(labels))
        row.set_selected(modes.index(self._config.schedule.order_mode))
        row.connect(
            "notify::selected",
            lambda r, _p: self._on_order_changed(modes[r.get_selected()]),
        )
        group.add(row)
        return group

    def _on_order_changed(self, mode: OrderMode) -> None:
        self._config.schedule.order_mode = mode
        self._loader.save(self._config)

    # ─── smart rules group ───────────────────────────────────

    def _build_rules_group(self) -> Gtk.Widget:
        group = Adw.PreferencesGroup(title="Smart Rules")

        for title, field in (
            ("Pause when on battery", "pause_on_battery"),
            ("Pause when a fullscreen app is running", "pause_on_fullscreen"),
            ("Change wallpaper on system wake", "change_on_wake"),
        ):
            row = Adw.SwitchRow(title=title)
            row.set_active(getattr(self._config.smart_rules, field))
            row.connect(
                "notify::active",
                lambda r, _p, key=field: self._on_rule_changed(key, r.get_active()),
            )
            group.add(row)

        return group

    def _on_rule_changed(self, field: str, value: bool) -> None:
        setattr(self._config.smart_rules, field, value)
        self._loader.save(self._config)

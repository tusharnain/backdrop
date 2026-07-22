"""Dashboard — current wallpaper preview + quick controls."""

from __future__ import annotations

import logging
from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, GLib, Gtk  # noqa: E402

from backdrop.exceptions import DaemonUnreachableError
from backdrop.gui.widgets.wallpaper_card import WallpaperCard
from backdrop.ipc.dbus_client import BackdropDBusClient

log = logging.getLogger(__name__)


class DashboardView(Gtk.Box):
    """Preview card + Previous / Pause / Next controls."""

    def __init__(self, *, client: BackdropDBusClient) -> None:
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        self.set_margin_top(24)
        self.set_margin_bottom(24)
        self.set_margin_start(24)
        self.set_margin_end(24)

        self._client = client
        self._card = WallpaperCard()
        self._toast_overlay = Adw.ToastOverlay()

        clamp = Adw.Clamp(maximum_size=900)
        clamp.set_child(self._card)

        self._toast_overlay.set_child(clamp)
        self.append(self._toast_overlay)
        self.append(self._build_controls())

        self._refresh()
        GLib.timeout_add_seconds(5, self._refresh)

    # ─── UI ──────────────────────────────────────────────────

    def _build_controls(self) -> Gtk.Widget:
        prev_btn = self._make_action_button("go-previous-symbolic", "Previous", self._on_previous)
        pause_btn = self._make_action_button("media-playback-pause-symbolic", "Pause", self._on_pause)
        next_btn = self._make_action_button("go-next-symbolic", "Next", self._on_next)

        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12, halign=Gtk.Align.CENTER)
        box.append(prev_btn)
        box.append(pause_btn)
        box.append(next_btn)
        return box

    @staticmethod
    def _make_action_button(icon: str, label: str, callback) -> Gtk.Button:  # type: ignore[no-untyped-def]
        button = Adw.ButtonContent(icon_name=icon, label=label)
        wrapper = Gtk.Button()
        wrapper.set_child(button)
        wrapper.add_css_class("pill")
        wrapper.connect("clicked", lambda _b: callback())
        return wrapper

    # ─── actions ─────────────────────────────────────────────

    def _on_previous(self) -> None:
        self._notify_todo("Previous wallpaper not yet implemented.")

    def _on_pause(self) -> None:
        self._safe_call(self._client.pause, "Paused rotation")

    def _on_next(self) -> None:
        self._safe_call(self._client.next, "Fetching next wallpaper…")

    # ─── polling ─────────────────────────────────────────────

    def _refresh(self) -> bool:
        try:
            info = self._client.get_current()
        except DaemonUnreachableError:
            self._card.show_placeholder("Daemon is not running")
            return True

        if info.is_set:
            self._card.show_wallpaper(
                path=Path(info.path),
                title=info.display_name,
                source=info.source,
                attribution=info.attribution or None,
            )
        else:
            self._card.show_placeholder()
        return True

    # ─── helpers ─────────────────────────────────────────────

    def _safe_call(self, action, success_message: str) -> None:  # type: ignore[no-untyped-def]
        try:
            action()
            self._notify(success_message)
        except DaemonUnreachableError as exc:
            self._notify(str(exc))

    def _notify(self, message: str) -> None:
        toast = Adw.Toast.new(message)
        toast.set_timeout(3)
        self._toast_overlay.add_toast(toast)

    def _notify_todo(self, message: str) -> None:
        log.info("dashboard TODO: %s", message)
        self._notify(message)

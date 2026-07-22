"""An ``Adw.ActionRow`` subclass representing one configured source."""

from __future__ import annotations

from collections.abc import Callable

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gtk  # noqa: E402


class SourceRow(Adw.ActionRow):
    """Row with a title, optional subtitle, a switch, and a delete button."""

    def __init__(
        self,
        *,
        title: str,
        subtitle: str = "",
        enabled: bool = True,
        on_toggle: Callable[[bool], None] | None = None,
        on_delete: Callable[[], None] | None = None,
    ) -> None:
        super().__init__()
        self.set_title(title)
        if subtitle:
            self.set_subtitle(subtitle)

        self._switch = Gtk.Switch()
        self._switch.set_active(enabled)
        self._switch.set_valign(Gtk.Align.CENTER)
        if on_toggle is not None:
            self._switch.connect(
                "notify::active",
                lambda sw, _pspec: on_toggle(sw.get_active()),
            )
        self.add_suffix(self._switch)

        if on_delete is not None:
            btn = Gtk.Button.new_from_icon_name("user-trash-symbolic")
            btn.add_css_class("flat")
            btn.set_valign(Gtk.Align.CENTER)
            btn.connect("clicked", lambda _b: on_delete())
            self.add_suffix(btn)

    @property
    def enabled(self) -> bool:
        return bool(self._switch.get_active())

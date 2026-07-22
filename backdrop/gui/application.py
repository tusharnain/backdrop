"""GTK application entry point.

Owns application-wide setup: GResource-like CSS load, action registration,
window lifecycle. Actual view logic is delegated to :mod:`backdrop.gui.window`.
"""

from __future__ import annotations

import logging
import sys
from importlib import resources

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gdk, Gio, Gtk  # noqa: E402  — must come after require_version

from backdrop.constants import APP_ID, APP_NAME
from backdrop.gui.window import MainWindow
from backdrop.logging_config import configure_logging

log = logging.getLogger(__name__)


class BackdropApplication(Adw.Application):
    """The single :class:`Adw.Application` instance."""

    def __init__(self) -> None:
        super().__init__(
            application_id=APP_ID,
            flags=Gio.ApplicationFlags.DEFAULT_FLAGS,
        )
        self._main_window: MainWindow | None = None

    # ─── lifecycle ───────────────────────────────────────────

    def do_startup(self) -> None:  # noqa: N802 — GObject vfunc
        Adw.Application.do_startup(self)
        self._load_css()
        self._register_actions()
        log.info("%s starting up", APP_NAME)

    def do_activate(self) -> None:  # noqa: N802
        if self._main_window is None:
            self._main_window = MainWindow(application=self)
        self._main_window.present()

    # ─── internals ───────────────────────────────────────────

    def _load_css(self) -> None:
        try:
            css_bytes = resources.files("backdrop.gui.resources").joinpath("style.css").read_bytes()
        except (FileNotFoundError, ModuleNotFoundError):
            log.debug("No custom CSS bundled — using defaults.")
            return

        provider = Gtk.CssProvider()
        provider.load_from_data(css_bytes)
        display = Gdk.Display.get_default()
        if display is not None:
            Gtk.StyleContext.add_provider_for_display(
                display,
                provider,
                Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
            )

    def _register_actions(self) -> None:
        for name, handler, accel in (
            ("quit", self._on_quit, ("<Primary>q",)),
            ("about", self._on_about, ()),
        ):
            action = Gio.SimpleAction.new(name, None)
            action.connect("activate", handler)
            self.add_action(action)
            if accel:
                self.set_accels_for_action(f"app.{name}", list(accel))

    # ─── action handlers ─────────────────────────────────────

    def _on_quit(self, *_args: object) -> None:
        self.quit()

    def _on_about(self, *_args: object) -> None:
        about = Adw.AboutWindow(
            transient_for=self._main_window,
            application_name=APP_NAME,
            application_icon=APP_ID,
            developer_name="Backdrop Contributors",
            version="0.1.0",
            website="https://github.com/backdrop-app/backdrop",
            license_type=Gtk.License.GPL_3_0,
        )
        about.present()


def main(argv: list[str] | None = None) -> int:
    """CLI entry point exported in ``pyproject.toml``."""
    configure_logging()
    app = BackdropApplication()
    return app.run(argv if argv is not None else sys.argv)


if __name__ == "__main__":
    raise SystemExit(main())

"""Main application window — adaptive sidebar + stack of views."""

from __future__ import annotations

from typing import cast

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gio, Gtk  # noqa: E402

from backdrop.constants import APP_NAME
from backdrop.gui.views.dashboard import DashboardView
from backdrop.gui.views.history import HistoryView
from backdrop.gui.views.schedule import ScheduleView
from backdrop.gui.views.settings import SettingsView
from backdrop.gui.views.sources import SourcesView
from backdrop.ipc.dbus_client import BackdropDBusClient


class _NavEntry:
    """Small holder that pairs an icon/title with the view widget."""

    __slots__ = ("icon_name", "title", "identifier", "widget")

    def __init__(self, *, identifier: str, title: str, icon_name: str, widget: Gtk.Widget) -> None:
        self.identifier = identifier
        self.title = title
        self.icon_name = icon_name
        self.widget = widget


class MainWindow(Adw.ApplicationWindow):
    """Adaptive main window with sidebar navigation and a view stack."""

    def __init__(self, *, application: Adw.Application) -> None:
        super().__init__(application=application, title=APP_NAME)
        self.set_default_size(1024, 720)
        self.set_size_request(360, 480)

        self._client = BackdropDBusClient()

        self._entries: list[_NavEntry] = [
            _NavEntry(
                identifier="dashboard",
                title="Dashboard",
                icon_name="image-x-generic-symbolic",
                widget=DashboardView(client=self._client),
            ),
            _NavEntry(
                identifier="sources",
                title="Sources",
                icon_name="folder-pictures-symbolic",
                widget=SourcesView(),
            ),
            _NavEntry(
                identifier="schedule",
                title="Schedule",
                icon_name="alarm-symbolic",
                widget=ScheduleView(),
            ),
            _NavEntry(
                identifier="history",
                title="History",
                icon_name="document-open-recent-symbolic",
                widget=HistoryView(client=self._client),
            ),
            _NavEntry(
                identifier="settings",
                title="Settings",
                icon_name="emblem-system-symbolic",
                widget=SettingsView(),
            ),
        ]

        self._build_ui()

    # ─── UI construction ─────────────────────────────────────

    def _build_ui(self) -> None:
        sidebar = self._build_sidebar()
        content = self._build_content_pane()

        split = Adw.NavigationSplitView()
        split.set_sidebar(sidebar)
        split.set_content(content)
        split.set_min_sidebar_width(220)
        split.set_max_sidebar_width(280)

        self.set_content(split)

    def _build_sidebar(self) -> Adw.NavigationPage:
        list_box = Gtk.ListBox()
        list_box.add_css_class("navigation-sidebar")
        list_box.set_selection_mode(Gtk.SelectionMode.SINGLE)

        for entry in self._entries:
            row = Gtk.ListBoxRow()
            row.set_selectable(True)
            hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
            hbox.set_margin_top(6)
            hbox.set_margin_bottom(6)
            hbox.set_margin_start(6)
            hbox.set_margin_end(6)
            hbox.append(Gtk.Image.new_from_icon_name(entry.icon_name))
            hbox.append(Gtk.Label(label=entry.title, xalign=0, hexpand=True))
            row.set_child(hbox)
            list_box.append(row)

        list_box.connect("row-selected", self._on_row_selected)
        list_box.select_row(list_box.get_row_at_index(0))

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_child(list_box)
        scrolled.set_hscrollbar_policy(Gtk.PolicyType.NEVER)

        header = Adw.HeaderBar()
        header.set_title_widget(Adw.WindowTitle(title=APP_NAME))

        toolbar = Adw.ToolbarView()
        toolbar.add_top_bar(header)
        toolbar.set_content(scrolled)

        page = Adw.NavigationPage(title=APP_NAME, child=toolbar)
        return page

    def _build_content_pane(self) -> Adw.NavigationPage:
        self._view_stack = Gtk.Stack()
        self._view_stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
        self._view_stack.set_transition_duration(180)
        for entry in self._entries:
            self._view_stack.add_named(entry.widget, entry.identifier)

        header = Adw.HeaderBar()
        self._title_widget = Adw.WindowTitle(title=self._entries[0].title)
        header.set_title_widget(self._title_widget)
        header.pack_end(self._build_menu_button())

        toolbar = Adw.ToolbarView()
        toolbar.add_top_bar(header)
        toolbar.set_content(self._view_stack)

        return Adw.NavigationPage(title=APP_NAME, child=toolbar)

    def _build_menu_button(self) -> Gtk.MenuButton:
        menu = Gio.Menu()
        menu.append("About Backdrop", "app.about")
        menu.append("Quit", "app.quit")
        button = Gtk.MenuButton()
        button.set_icon_name("open-menu-symbolic")
        button.set_menu_model(menu)
        return button

    # ─── callbacks ───────────────────────────────────────────

    def _on_row_selected(self, _list_box: Gtk.ListBox, row: Gtk.ListBoxRow | None) -> None:
        if row is None:
            return
        index = row.get_index()
        entry = self._entries[index]
        self._view_stack.set_visible_child_name(entry.identifier)
        cast(Adw.WindowTitle, self._title_widget).set_title(entry.title)

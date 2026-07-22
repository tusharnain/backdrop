"""Sources view — manage local folders and online providers."""

from __future__ import annotations

import logging
from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gio, Gtk  # noqa: E402

from backdrop.config import ConfigLoader
from backdrop.config.schema import LocalFolderConfig
from backdrop.core.enums import ProviderKind
from backdrop.gui.widgets.source_row import SourceRow

log = logging.getLogger(__name__)

_PROVIDER_META: dict[ProviderKind, tuple[str, str]] = {
    ProviderKind.NASA_APOD: ("NASA APOD", "Astronomy Picture of the Day"),
    ProviderKind.BING: ("Bing Daily", "Bing's featured image of the day"),
    ProviderKind.UNSPLASH: ("Unsplash", "Requires a free API key"),
    ProviderKind.REDDIT: ("Reddit", "Top posts from a subreddit"),
    ProviderKind.WIKIMEDIA: ("Wikimedia POTD", "Picture of the Day"),
}


class SourcesView(Gtk.Box):
    """Local folders on top, online IOTD providers below."""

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

        content.append(self._build_folders_group())
        content.append(self._build_online_group())

        clamp.set_child(content)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_child(clamp)
        scrolled.set_vexpand(True)
        self.append(scrolled)

    # ─── folder group ────────────────────────────────────────

    def _build_folders_group(self) -> Gtk.Widget:
        self._folders_group = Adw.PreferencesGroup(
            title="Local Folders",
            description="Backdrop rotates through images from these folders.",
        )

        add_row = Adw.ActionRow(title="Add folder…", activatable=True)
        add_row.add_prefix(Gtk.Image.new_from_icon_name("list-add-symbolic"))
        add_row.connect("activated", lambda _row: self._pick_folder())
        self._folders_group.add(add_row)

        self._folder_rows: list[SourceRow] = []
        for folder in self._config.folders:
            self._folders_group.add(self._make_folder_row(folder))

        return self._folders_group

    def _make_folder_row(self, folder: LocalFolderConfig) -> SourceRow:
        row = SourceRow(
            title=folder.path.name or str(folder.path),
            subtitle=str(folder.path),
            enabled=folder.enabled,
            on_toggle=lambda active, path=folder.path: self._on_folder_toggled(path, active),
            on_delete=lambda path=folder.path: self._on_folder_deleted(path),
        )
        self._folder_rows.append(row)
        return row

    def _pick_folder(self) -> None:
        dialog = Gtk.FileDialog.new()
        dialog.set_title("Choose a folder")
        dialog.select_folder(self._root_window(), None, self._on_folder_chosen)

    def _on_folder_chosen(self, dialog: Gtk.FileDialog, result: Gio.AsyncResult) -> None:
        try:
            folder: Gio.File | None = dialog.select_folder_finish(result)
        except Exception:  # noqa: BLE001
            return
        if folder is None:
            return
        path = Path(folder.get_path() or "")
        if not path.exists():
            return

        cfg = LocalFolderConfig(path=path)
        self._config.folders.append(cfg)
        self._loader.save(self._config)
        self._folders_group.add(self._make_folder_row(cfg))
        log.info("added folder: %s", path)

    def _on_folder_toggled(self, path: Path, active: bool) -> None:
        for folder in self._config.folders:
            if folder.path == path:
                folder.enabled = active
        self._loader.save(self._config)

    def _on_folder_deleted(self, path: Path) -> None:
        self._config.folders = [f for f in self._config.folders if f.path != path]
        self._loader.save(self._config)
        log.info("removed folder: %s", path)

    # ─── online group ────────────────────────────────────────

    def _build_online_group(self) -> Gtk.Widget:
        group = Adw.PreferencesGroup(
            title="Online — Image of the Day",
            description="Daily curated images from public sources.",
        )
        for provider in self._config.providers:
            title, subtitle = _PROVIDER_META.get(
                provider.kind, (provider.kind.value, "")
            )
            row = SourceRow(
                title=title,
                subtitle=subtitle,
                enabled=provider.enabled,
                on_toggle=lambda active, kind=provider.kind: self._on_provider_toggled(kind, active),
            )
            group.add(row)
        return group

    def _on_provider_toggled(self, kind: ProviderKind, active: bool) -> None:
        for provider in self._config.providers:
            if provider.kind is kind:
                provider.enabled = active
        self._loader.save(self._config)

    # ─── helpers ─────────────────────────────────────────────

    def _root_window(self) -> Gtk.Window | None:
        root = self.get_root()
        return root if isinstance(root, Gtk.Window) else None

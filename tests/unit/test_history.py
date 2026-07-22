"""Tests for :class:`HistoryStore`."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from backdrop.core.enums import ProviderKind
from backdrop.core.models import Wallpaper
from backdrop.daemon.history import HistoryStore


def _make_wallpaper(path: Path, name: str = "sample") -> Wallpaper:
    return Wallpaper(
        path=path,
        source=ProviderKind.LOCAL,
        display_name=name,
        fetched_at=datetime.now(UTC),
    )


def test_record_and_list_recent(tmp_path: Path) -> None:
    store = HistoryStore(tmp_path / "history.sqlite")

    for i in range(5):
        store.record(_make_wallpaper(tmp_path / f"{i}.jpg", f"pic-{i}"))

    recent = store.list_recent(limit=3)
    assert len(recent) == 3
    assert recent[0].display_name == "pic-4"


def test_favorite_flow(tmp_path: Path) -> None:
    store = HistoryStore(tmp_path / "history.sqlite")
    ids = [store.record(_make_wallpaper(tmp_path / f"{i}.jpg")) for i in range(3)]

    store.set_favorite(ids[1], favorite=True)
    favs = store.list_favorites()
    assert len(favs) == 1


def test_prune_keeps_favorites(tmp_path: Path) -> None:
    store = HistoryStore(tmp_path / "history.sqlite")
    ids = [store.record(_make_wallpaper(tmp_path / f"{i}.jpg")) for i in range(10)]
    store.set_favorite(ids[0], favorite=True)

    deleted = store.prune(keep=3)
    remaining = list(store.list_recent(limit=100))

    assert deleted == 10 - 3 - 1  # 10 total − 3 kept − 1 favorite always kept
    assert any(w.is_favorite for w in remaining)

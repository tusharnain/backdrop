"""Tests for :class:`LocalFolderProvider`."""

from __future__ import annotations

from pathlib import Path

import pytest

from backdrop.exceptions import NoImagesAvailableError, ProviderUnavailableError
from backdrop.providers.local import LocalFolderProvider


async def test_local_provider_finds_images(tmp_path: Path) -> None:
    (tmp_path / "a.jpg").write_bytes(b"data")
    (tmp_path / "b.png").write_bytes(b"data")
    (tmp_path / "not-an-image.txt").write_text("hi")

    provider = LocalFolderProvider(folder_path=tmp_path, recursive=False)
    wallpaper = await provider.fetch_next()

    assert wallpaper.path.suffix in {".jpg", ".png"}
    assert wallpaper.path.parent == tmp_path


async def test_recursive_scan_picks_nested_images(tmp_path: Path) -> None:
    subdir = tmp_path / "nested"
    subdir.mkdir()
    (subdir / "deep.jpg").write_bytes(b"data")

    provider = LocalFolderProvider(folder_path=tmp_path, recursive=True)
    wallpaper = await provider.fetch_next()

    assert wallpaper.path == subdir / "deep.jpg"


async def test_empty_folder_raises(tmp_path: Path) -> None:
    provider = LocalFolderProvider(folder_path=tmp_path, recursive=True)
    with pytest.raises(NoImagesAvailableError):
        await provider.fetch_next()


async def test_missing_folder_raises(tmp_path: Path) -> None:
    provider = LocalFolderProvider(folder_path=tmp_path / "missing", recursive=True)
    with pytest.raises(ProviderUnavailableError):
        await provider.fetch_next()

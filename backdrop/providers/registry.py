"""Provider registry and factory.

Consumers pass a :class:`ProviderConfig` and get back an instantiated
:class:`BaseProvider`. Concrete classes are wired here so the rest of
the app never imports them directly.
"""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar

import httpx

from backdrop.config.schema import LocalFolderConfig, ProviderConfig
from backdrop.core.enums import ProviderKind
from backdrop.providers.base import BaseProvider
from backdrop.providers.bing import BingDailyProvider
from backdrop.providers.local import LocalFolderProvider
from backdrop.providers.nasa_apod import NasaApodProvider
from backdrop.providers.reddit import RedditProvider
from backdrop.providers.unsplash import UnsplashProvider
from backdrop.providers.wikimedia import WikimediaProvider


class ProviderRegistry:
    """Map :class:`ProviderKind` to a concrete provider class."""

    _MAP: ClassVar[dict[ProviderKind, type[BaseProvider]]] = {
        ProviderKind.NASA_APOD: NasaApodProvider,
        ProviderKind.BING: BingDailyProvider,
        ProviderKind.UNSPLASH: UnsplashProvider,
        ProviderKind.REDDIT: RedditProvider,
        ProviderKind.WIKIMEDIA: WikimediaProvider,
    }

    @classmethod
    def resolve(cls, kind: ProviderKind) -> type[BaseProvider]:
        try:
            return cls._MAP[kind]
        except KeyError as exc:
            raise KeyError(f"No provider class registered for {kind!r}") from exc


def create_provider(
    provider_config: ProviderConfig,
    *,
    download_dir: Path,
    http_client: httpx.AsyncClient | None = None,
) -> BaseProvider:
    """Instantiate an online provider from its config entry."""
    cls = ProviderRegistry.resolve(provider_config.kind)
    return cls(
        download_dir=download_dir,
        http_client=http_client,
        api_key=provider_config.api_key,
        params=provider_config.params,
    )


def create_local_provider(folder: LocalFolderConfig) -> LocalFolderProvider:
    """Instantiate a local-folder provider from its config entry."""
    return LocalFolderProvider(folder_path=folder.path, recursive=folder.recursive)

"""Image providers — one per source.

Every concrete provider subclasses :class:`BaseProvider` and is registered
in :data:`_REGISTRY`. Callers should use :func:`create_provider` rather
than importing concrete classes so new providers can be added without
touching consumer code.
"""

from __future__ import annotations

from backdrop.core.enums import ProviderKind
from backdrop.providers.base import BaseProvider
from backdrop.providers.bing import BingDailyProvider
from backdrop.providers.local import LocalFolderProvider
from backdrop.providers.nasa_apod import NasaApodProvider
from backdrop.providers.reddit import RedditProvider
from backdrop.providers.registry import ProviderRegistry, create_provider
from backdrop.providers.unsplash import UnsplashProvider
from backdrop.providers.wikimedia import WikimediaProvider

__all__ = [
    "BaseProvider",
    "BingDailyProvider",
    "LocalFolderProvider",
    "NasaApodProvider",
    "ProviderKind",
    "ProviderRegistry",
    "RedditProvider",
    "UnsplashProvider",
    "WikimediaProvider",
    "create_provider",
]

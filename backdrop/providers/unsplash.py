"""Unsplash random photo provider.

Requires a free API key from ``https://unsplash.com/developers``. The
``params`` dict can steer the selection with ``topics``, ``collections``,
``query``, or ``orientation``. See the Unsplash API docs for values.
"""

from __future__ import annotations

from typing import Any

from backdrop.core.enums import ProviderKind
from backdrop.core.models import Wallpaper
from backdrop.exceptions import NoImagesAvailableError, ProviderAuthError, ProviderUnavailableError
from backdrop.providers.base import BaseOnlineProvider


class UnsplashProvider(BaseOnlineProvider):
    """Fetch a random image from Unsplash."""

    kind = ProviderKind.UNSPLASH

    _ENDPOINT = "https://api.unsplash.com/photos/random"

    async def fetch_next(self) -> Wallpaper:
        if not self._api_key:
            raise ProviderAuthError("Unsplash requires an API key")

        params: dict[str, str] = {"orientation": "landscape"}
        for key in ("topics", "collections", "query", "orientation", "content_filter"):
            value = self._params.get(key)
            if value:
                params[key] = value

        headers = {"Authorization": f"Client-ID {self._api_key}"}
        try:
            response = await self._client.get(self._ENDPOINT, params=params, headers=headers)
            if response.status_code == 401:
                raise ProviderAuthError("Unsplash rejected the API key")
            response.raise_for_status()
            payload: dict[str, Any] = response.json()
        except ProviderAuthError:
            raise
        except Exception as exc:
            raise ProviderUnavailableError(f"Unsplash request failed: {exc}") from exc

        urls = payload.get("urls") or {}
        image_url = urls.get("full") or urls.get("raw") or urls.get("regular")
        if not image_url:
            raise NoImagesAvailableError("Unsplash payload missing image URL")

        description = payload.get("description") or payload.get("alt_description") or "Unsplash"
        photographer = (payload.get("user") or {}).get("name") or "Unsplash"

        local_path = await self._download(image_url, suffix=".jpg")
        return self._build_wallpaper(
            path=local_path,
            display_name=description,
            source_url=payload.get("links", {}).get("html"),
            attribution=f"Photo by {photographer} on Unsplash",
        )

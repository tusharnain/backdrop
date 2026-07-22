"""Bing Daily Wallpaper.

Uses the unofficial but long-stable HPImageArchive endpoint. No API key
required.  Bing exposes the last eight images, we always grab the newest.
"""

from __future__ import annotations

from typing import Any

from backdrop.core.enums import ProviderKind
from backdrop.core.models import Wallpaper
from backdrop.exceptions import NoImagesAvailableError, ProviderUnavailableError
from backdrop.providers.base import BaseOnlineProvider


class BingDailyProvider(BaseOnlineProvider):
    """Fetch Bing's featured image of the day."""

    kind = ProviderKind.BING

    _ENDPOINT = "https://www.bing.com/HPImageArchive.aspx"
    _BASE = "https://www.bing.com"

    async def fetch_next(self) -> Wallpaper:
        params = {
            "format": "js",
            "idx": self._params.get("idx", "0"),
            "n": "1",
            "mkt": self._params.get("mkt", "en-US"),
        }
        try:
            response = await self._client.get(self._ENDPOINT, params=params)
            response.raise_for_status()
            payload: dict[str, Any] = response.json()
        except Exception as exc:
            raise ProviderUnavailableError(f"Bing request failed: {exc}") from exc

        images = payload.get("images") or []
        if not images:
            raise NoImagesAvailableError("Bing returned no images")

        image = images[0]
        url_path = image.get("url", "")
        if not url_path:
            raise NoImagesAvailableError("Bing image entry missing URL")

        image_url = self._BASE + url_path
        title = image.get("title") or "Bing Daily"
        copyright_ = image.get("copyright") or "Bing"

        local_path = await self._download(image_url, suffix=".jpg")
        return self._build_wallpaper(
            path=local_path,
            display_name=title,
            source_url=image_url,
            attribution=copyright_,
        )

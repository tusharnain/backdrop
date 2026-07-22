"""NASA Astronomy Picture of the Day.

Uses the public API at ``api.nasa.gov``. An API key is optional — the
``DEMO_KEY`` works but is rate-limited to 30 req/hour. Users should
supply their own key from ``https://api.nasa.gov`` for reliability.
"""

from __future__ import annotations

from typing import Any

from backdrop.core.enums import ProviderKind
from backdrop.core.models import Wallpaper
from backdrop.exceptions import NoImagesAvailableError, ProviderUnavailableError
from backdrop.providers.base import BaseOnlineProvider


class NasaApodProvider(BaseOnlineProvider):
    """Fetch NASA's Astronomy Picture of the Day."""

    kind = ProviderKind.NASA_APOD

    _ENDPOINT = "https://api.nasa.gov/planetary/apod"

    async def fetch_next(self) -> Wallpaper:
        params = {"api_key": self._api_key or "DEMO_KEY"}
        try:
            response = await self._client.get(self._ENDPOINT, params=params)
            response.raise_for_status()
            payload: dict[str, Any] = response.json()
        except Exception as exc:
            raise ProviderUnavailableError(f"NASA APOD request failed: {exc}") from exc

        # APOD returns a video some days — skip those.
        if payload.get("media_type") != "image":
            raise NoImagesAvailableError("APOD today is not an image")

        image_url = payload.get("hdurl") or payload.get("url")
        if not image_url:
            raise NoImagesAvailableError("APOD payload missing image URL")

        title = payload.get("title") or "NASA APOD"
        copyright_ = payload.get("copyright") or "NASA/APOD"

        local_path = await self._download(image_url, suffix=".jpg")
        return self._build_wallpaper(
            path=local_path,
            display_name=title,
            source_url=image_url,
            attribution=copyright_,
        )

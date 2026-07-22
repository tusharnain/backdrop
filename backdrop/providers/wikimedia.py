"""Wikimedia Commons Picture of the Day.

Uses the MediaWiki API to fetch the ``Template:Potd/YYYY-MM-DD`` page,
then resolves the underlying image URL. No API key required.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from backdrop.core.enums import ProviderKind
from backdrop.core.models import Wallpaper
from backdrop.exceptions import NoImagesAvailableError, ProviderUnavailableError
from backdrop.providers.base import BaseOnlineProvider


class WikimediaProvider(BaseOnlineProvider):
    """Fetch today's Wikimedia Commons Picture of the Day."""

    kind = ProviderKind.WIKIMEDIA

    _ENDPOINT = "https://commons.wikimedia.org/w/api.php"

    async def fetch_next(self) -> Wallpaper:
        today = datetime.now(UTC).strftime("%Y-%m-%d")
        title = f"Template:Potd/{today}"

        # Step 1 — resolve the file name referenced by the POTD template.
        try:
            first = await self._client.get(
                self._ENDPOINT,
                params={
                    "action": "expandtemplates",
                    "text": f"{{{{{title}}}}}",
                    "prop": "wikitext",
                    "format": "json",
                },
            )
            first.raise_for_status()
            first_payload: dict[str, Any] = first.json()
        except Exception as exc:
            raise ProviderUnavailableError(f"Wikimedia lookup failed: {exc}") from exc

        expanded = ((first_payload.get("expandtemplates") or {}).get("wikitext") or "").strip()
        if not expanded:
            raise NoImagesAvailableError("Wikimedia POTD template empty")

        file_name = expanded.strip().splitlines()[0].strip()
        if not file_name:
            raise NoImagesAvailableError("Wikimedia POTD filename missing")

        # Step 2 — resolve the direct image URL.
        try:
            second = await self._client.get(
                self._ENDPOINT,
                params={
                    "action": "query",
                    "titles": f"File:{file_name}",
                    "prop": "imageinfo",
                    "iiprop": "url|extmetadata",
                    "format": "json",
                },
            )
            second.raise_for_status()
            second_payload: dict[str, Any] = second.json()
        except Exception as exc:
            raise ProviderUnavailableError(f"Wikimedia image resolve failed: {exc}") from exc

        pages = (second_payload.get("query") or {}).get("pages") or {}
        info = next(iter(pages.values()), {}).get("imageinfo") or []
        if not info:
            raise NoImagesAvailableError("Wikimedia imageinfo missing")

        image_url = info[0].get("url")
        if not image_url:
            raise NoImagesAvailableError("Wikimedia image URL missing")

        metadata = info[0].get("extmetadata") or {}
        artist = (metadata.get("Artist") or {}).get("value") or "Wikimedia contributors"
        description = (metadata.get("ImageDescription") or {}).get("value") or file_name

        suffix = "." + image_url.rsplit(".", 1)[-1].lower()
        local_path = await self._download(image_url, suffix=suffix)
        return self._build_wallpaper(
            path=local_path,
            display_name=file_name,
            source_url=image_url,
            attribution=f"{_strip_html(artist)} — via Wikimedia Commons",
        )


def _strip_html(value: str) -> str:
    """Very cheap HTML stripper for the small snippets Wikimedia returns."""
    result: list[str] = []
    inside_tag = False
    for char in value:
        if char == "<":
            inside_tag = True
        elif char == ">":
            inside_tag = False
        elif not inside_tag:
            result.append(char)
    return "".join(result).strip()

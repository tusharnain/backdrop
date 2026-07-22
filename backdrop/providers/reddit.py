"""Reddit top-post provider.

Uses the public JSON endpoint of any subreddit — no OAuth required for
read-only access. ``params['subreddit']`` selects the community
(defaults to ``EarthPorn``), ``params['time']`` selects the ranking
window (``day``, ``week``, ``month``, ``year``, ``all``).
"""

from __future__ import annotations

import random
from typing import Any

from backdrop.constants import IMAGE_EXTENSIONS
from backdrop.core.enums import ProviderKind
from backdrop.core.models import Wallpaper
from backdrop.exceptions import NoImagesAvailableError, ProviderUnavailableError
from backdrop.providers.base import BaseOnlineProvider


class RedditProvider(BaseOnlineProvider):
    """Fetch a random top image post from a subreddit."""

    kind = ProviderKind.REDDIT

    _BASE = "https://www.reddit.com/r/{subreddit}/top.json"

    async def fetch_next(self) -> Wallpaper:
        subreddit = self._params.get("subreddit", "EarthPorn")
        window = self._params.get("time", "day")
        limit = int(self._params.get("limit", "25"))

        url = self._BASE.format(subreddit=subreddit)
        query = {"t": window, "limit": str(limit)}
        try:
            response = await self._client.get(url, params=query)
            response.raise_for_status()
            payload: dict[str, Any] = response.json()
        except Exception as exc:
            raise ProviderUnavailableError(f"Reddit request failed: {exc}") from exc

        posts = ((payload.get("data") or {}).get("children") or [])
        candidates = [
            post["data"]
            for post in posts
            if post.get("data") and self._looks_like_image(post["data"].get("url", ""))
        ]
        if not candidates:
            raise NoImagesAvailableError(f"No image posts in r/{subreddit}")

        chosen = random.choice(candidates)
        image_url = chosen["url"]
        title = chosen.get("title") or f"r/{subreddit}"
        author = chosen.get("author") or "reddit"

        suffix = "." + image_url.rsplit(".", 1)[-1].split("?")[0].lower()
        if suffix not in IMAGE_EXTENSIONS:
            suffix = ".jpg"

        local_path = await self._download(image_url, suffix=suffix)
        return self._build_wallpaper(
            path=local_path,
            display_name=title,
            source_url=f"https://reddit.com{chosen.get('permalink', '')}",
            attribution=f"u/{author} on r/{subreddit}",
        )

    # ─── helpers ─────────────────────────────────────────────

    @staticmethod
    def _looks_like_image(url: str) -> bool:
        lowered = url.lower().split("?")[0]
        return any(lowered.endswith(ext) for ext in IMAGE_EXTENSIONS)

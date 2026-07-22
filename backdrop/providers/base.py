"""Abstract base classes for image providers.

Two layers of abstraction:

* :class:`BaseProvider`       — the interface every provider satisfies.
* :class:`BaseOnlineProvider` — adds HTTP client + caching for the
  providers that fetch images over the network.

Local (filesystem) providers only need :class:`BaseProvider`.
"""

from __future__ import annotations

import hashlib
import logging
from abc import ABC, abstractmethod
from datetime import UTC, datetime
from pathlib import Path

import httpx

from backdrop.constants import HTTP_TIMEOUT_SECONDS, HTTP_USER_AGENT
from backdrop.core.enums import ProviderKind
from backdrop.core.models import Wallpaper
from backdrop.exceptions import ProviderUnavailableError

log = logging.getLogger(__name__)


class BaseProvider(ABC):
    """Interface for any image source."""

    #: Enum tag written to :class:`Wallpaper.source`.
    kind: ProviderKind

    @property
    def name(self) -> str:
        return self.kind.value

    @abstractmethod
    async def fetch_next(self) -> Wallpaper:
        """Return the next wallpaper this provider wants to serve."""

    async def aclose(self) -> None:  # noqa: B027 — intentional no-op base
        """Release resources. Override if the provider owns any."""
        return None

    # ─── helpers ─────────────────────────────────────────────

    def _build_wallpaper(
        self,
        *,
        path: Path,
        display_name: str,
        source_url: str | None = None,
        attribution: str | None = None,
    ) -> Wallpaper:
        return Wallpaper(
            path=path,
            source=self.kind,
            display_name=display_name,
            fetched_at=datetime.now(UTC),
            source_url=source_url,
            attribution=attribution,
        )


class BaseOnlineProvider(BaseProvider):
    """Common infrastructure for providers that download images."""

    def __init__(
        self,
        *,
        download_dir: Path,
        http_client: httpx.AsyncClient | None = None,
        api_key: str | None = None,
        params: dict[str, str] | None = None,
    ) -> None:
        self._download_dir = download_dir
        self._download_dir.mkdir(parents=True, exist_ok=True)
        self._api_key = api_key
        self._params = params or {}
        self._client = http_client or httpx.AsyncClient(
            timeout=HTTP_TIMEOUT_SECONDS,
            http2=True,
            follow_redirects=True,
            headers={"User-Agent": HTTP_USER_AGENT},
        )
        self._owns_client = http_client is None

    async def aclose(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    # ─── download helper ─────────────────────────────────────

    async def _download(self, url: str, *, suffix: str = ".jpg") -> Path:
        """Cache-aware streaming download. Filename is the SHA-256 of the URL."""
        digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:24]
        target = self._download_dir / f"{self.kind.value}-{digest}{suffix}"
        if target.exists() and target.stat().st_size > 0:
            log.debug("[%s] cache hit for %s", self.name, url)
            return target

        try:
            async with self._client.stream("GET", url) as response:
                response.raise_for_status()
                tmp = target.with_suffix(target.suffix + ".part")
                with tmp.open("wb") as fh:
                    async for chunk in response.aiter_bytes(64 * 1024):
                        fh.write(chunk)
                tmp.replace(target)
        except httpx.HTTPError as exc:
            raise ProviderUnavailableError(f"[{self.name}] download failed: {exc}") from exc

        log.info("[%s] downloaded %s -> %s", self.name, url, target.name)
        return target

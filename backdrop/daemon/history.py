"""SQLite-backed history of wallpapers the daemon has applied.

Kept small on purpose: a single table, no ORM, no migrations framework
(we handle schema evolution with ``PRAGMA user_version``). The daemon
writes; the GUI only reads.
"""

from __future__ import annotations

import logging
import sqlite3
import threading
from collections.abc import Sequence
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Iterator

from backdrop.core.enums import ProviderKind
from backdrop.core.models import Wallpaper

log = logging.getLogger(__name__)

_SCHEMA_VERSION = 1

_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS wallpapers (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    path           TEXT    NOT NULL,
    source         TEXT    NOT NULL,
    display_name   TEXT    NOT NULL,
    source_url     TEXT,
    attribution    TEXT,
    fetched_at     TEXT    NOT NULL,
    applied_at     TEXT    NOT NULL,
    is_favorite    INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_wallpapers_applied_at
    ON wallpapers(applied_at DESC);
CREATE INDEX IF NOT EXISTS idx_wallpapers_favorite
    ON wallpapers(is_favorite) WHERE is_favorite = 1;
"""


class HistoryStore:
    """Thread-safe SQLite wrapper for wallpaper history + favorites."""

    def __init__(self, db_path: Path) -> None:
        self._db_path = db_path
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._init_schema()

    # ─── writes ──────────────────────────────────────────────

    def record(self, wallpaper: Wallpaper) -> int:
        """Insert a row for a wallpaper that was just applied."""
        applied_at = datetime.now(UTC).isoformat()
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO wallpapers
                    (path, source, display_name, source_url, attribution,
                     fetched_at, applied_at, is_favorite)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    str(wallpaper.path),
                    wallpaper.source.value,
                    wallpaper.display_name,
                    wallpaper.source_url,
                    wallpaper.attribution,
                    wallpaper.fetched_at.isoformat(),
                    applied_at,
                    int(wallpaper.is_favorite),
                ),
            )
            new_id = int(cursor.lastrowid or 0)
        log.debug("history: recorded id=%s path=%s", new_id, wallpaper.path)
        return new_id

    def set_favorite(self, wallpaper_id: int, *, favorite: bool) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE wallpapers SET is_favorite = ? WHERE id = ?",
                (int(favorite), wallpaper_id),
            )

    def prune(self, keep: int) -> int:
        """Delete non-favorite rows past the ``keep`` most recent."""
        with self._connect() as conn:
            cursor = conn.execute(
                """
                DELETE FROM wallpapers
                WHERE is_favorite = 0
                  AND id NOT IN (
                    SELECT id FROM wallpapers
                    WHERE is_favorite = 0
                    ORDER BY applied_at DESC
                    LIMIT ?
                  )
                """,
                (keep,),
            )
        deleted = cursor.rowcount
        if deleted:
            log.info("history: pruned %d old entries", deleted)
        return deleted

    # ─── reads ───────────────────────────────────────────────

    def list_recent(self, limit: int = 50) -> Sequence[Wallpaper]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM wallpapers ORDER BY applied_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [_row_to_wallpaper(row) for row in rows]

    def list_favorites(self) -> Sequence[Wallpaper]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM wallpapers WHERE is_favorite = 1 ORDER BY applied_at DESC"
            ).fetchall()
        return [_row_to_wallpaper(row) for row in rows]

    # ─── internals ───────────────────────────────────────────

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        with self._lock:
            conn = sqlite3.connect(self._db_path)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON")
            try:
                yield conn
                conn.commit()
            finally:
                conn.close()

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(_SCHEMA_SQL)
            current = int(conn.execute("PRAGMA user_version").fetchone()[0])
            if current < _SCHEMA_VERSION:
                conn.execute(f"PRAGMA user_version = {_SCHEMA_VERSION}")


def _row_to_wallpaper(row: sqlite3.Row) -> Wallpaper:
    return Wallpaper(
        path=Path(row["path"]),
        source=ProviderKind(row["source"]),
        display_name=row["display_name"],
        fetched_at=datetime.fromisoformat(row["fetched_at"]),
        is_favorite=bool(row["is_favorite"]),
        source_url=row["source_url"],
        attribution=row["attribution"],
    )

"""Wallpaper scheduling logic.

Owns an :class:`AsyncIOScheduler` and one recurring job that calls the
supplied ``on_tick`` coroutine every ``interval_seconds``. The daemon
tells the scheduler when to start, pause, resume, or reschedule.
"""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

log = logging.getLogger(__name__)

_JOB_ID = "backdrop.rotate"


class WallpaperScheduler:
    """Fire an async callback on a fixed interval, with pause/resume."""

    def __init__(
        self,
        *,
        on_tick: Callable[[], Awaitable[None]],
        interval_seconds: int,
    ) -> None:
        self._on_tick = on_tick
        self._interval = interval_seconds
        self._scheduler = AsyncIOScheduler()

    # ─── lifecycle ───────────────────────────────────────────

    def start(self) -> None:
        if self._scheduler.running:
            return
        self._scheduler.add_job(
            self._on_tick,
            trigger=IntervalTrigger(seconds=self._interval),
            id=_JOB_ID,
            replace_existing=True,
            coalesce=True,
            max_instances=1,
        )
        self._scheduler.start()
        log.info("scheduler started (every %ds)", self._interval)

    def shutdown(self) -> None:
        if self._scheduler.running:
            self._scheduler.shutdown(wait=False)
            log.info("scheduler stopped")

    # ─── controls ────────────────────────────────────────────

    def pause(self) -> None:
        if _JOB_ID in {j.id for j in self._scheduler.get_jobs()}:
            self._scheduler.pause_job(_JOB_ID)
            log.info("scheduler paused")

    def resume(self) -> None:
        if _JOB_ID in {j.id for j in self._scheduler.get_jobs()}:
            self._scheduler.resume_job(_JOB_ID)
            log.info("scheduler resumed")

    def reschedule(self, interval_seconds: int) -> None:
        self._interval = interval_seconds
        if _JOB_ID in {j.id for j in self._scheduler.get_jobs()}:
            self._scheduler.reschedule_job(
                _JOB_ID,
                trigger=IntervalTrigger(seconds=interval_seconds),
            )
            log.info("scheduler rescheduled (every %ds)", interval_seconds)

    def trigger_now(self) -> None:
        """Fire the tick callback immediately (without waiting for the interval)."""
        if _JOB_ID in {j.id for j in self._scheduler.get_jobs()}:
            job = self._scheduler.get_job(_JOB_ID)
            if job is not None:
                job.modify(next_run_time=None)
                self._scheduler.add_job(self._on_tick, id=f"{_JOB_ID}.oneshot", replace_existing=True)

    @property
    def interval_seconds(self) -> int:
        return self._interval

    @property
    def is_running(self) -> bool:
        return self._scheduler.running

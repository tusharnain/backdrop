"""Backdrop background daemon.

The daemon owns the scheduler, history store, and the D-Bus service the
GUI and CLI talk to. Only :class:`BackdropDaemon` should be imported
from outside this package.
"""

from __future__ import annotations

from backdrop.daemon.history import HistoryStore
from backdrop.daemon.scheduler import WallpaperScheduler
from backdrop.daemon.service import BackdropDaemon

__all__ = ["BackdropDaemon", "HistoryStore", "WallpaperScheduler"]

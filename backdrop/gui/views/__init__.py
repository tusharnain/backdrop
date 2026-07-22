"""One class per view (screen) shown in the main window's stack."""

from __future__ import annotations

from backdrop.gui.views.dashboard import DashboardView
from backdrop.gui.views.history import HistoryView
from backdrop.gui.views.schedule import ScheduleView
from backdrop.gui.views.settings import SettingsView
from backdrop.gui.views.sources import SourcesView

__all__ = [
    "DashboardView",
    "HistoryView",
    "ScheduleView",
    "SettingsView",
    "SourcesView",
]

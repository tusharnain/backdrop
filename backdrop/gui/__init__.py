"""GTK4 + libadwaita front-end.

The GUI is a thin client over the D-Bus service — it never touches
providers, setters, or the scheduler directly. Everything user-visible
lives here: application shell, main window, widgets, views, tray.
"""

from __future__ import annotations

from backdrop.gui.application import BackdropApplication, main

__all__ = ["BackdropApplication", "main"]

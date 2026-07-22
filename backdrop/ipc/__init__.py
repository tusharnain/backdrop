"""Inter-process communication between the daemon, the GUI, and the CLI.

The daemon publishes a D-Bus session-bus service under
:data:`backdrop.constants.DBUS_SERVICE_NAME`. Everything else in the app
talks to it exclusively through :class:`BackdropDBusClient`.
"""

from __future__ import annotations

from backdrop.ipc.dbus_client import BackdropDBusClient
from backdrop.ipc.dbus_service import BackdropDBusService, serve_dbus

__all__ = ["BackdropDBusClient", "BackdropDBusService", "serve_dbus"]

"""CLI implementation using Click + Rich for output."""

from __future__ import annotations

import sys
from typing import cast

import click
from rich.console import Console
from rich.table import Table

from backdrop import __version__
from backdrop.constants import APP_NAME
from backdrop.exceptions import DaemonUnreachableError
from backdrop.ipc.dbus_client import BackdropDBusClient

_console = Console()


@click.group(help=f"{APP_NAME} — control the wallpaper daemon.")
@click.version_option(__version__, prog_name=APP_NAME)
def cli() -> None:
    """Top-level Click group."""


# ─────────────────────────────────────────────────────────────
# Commands
# ─────────────────────────────────────────────────────────────
@cli.command(help="Apply the next wallpaper immediately.")
def next() -> None:  # noqa: A001 — Click command names shadow builtins
    _call(lambda c: c.next(), "Requested next wallpaper.")


@cli.command(help="Pause the rotation scheduler.")
def pause() -> None:
    _call(lambda c: c.pause(), "Rotation paused.")


@cli.command(help="Resume the rotation scheduler.")
def resume() -> None:
    _call(lambda c: c.resume(), "Rotation resumed.")


@cli.command(help="Reload the config from disk without restarting.")
def reload() -> None:
    _call(lambda c: c.reload_config(), "Config reloaded.")


@cli.command(help="Show the current wallpaper and daemon state.")
def status() -> None:
    client = BackdropDBusClient()
    try:
        state = client.get_state()
        current = client.get_current()
    except DaemonUnreachableError as exc:
        _console.print(f"[red]{exc}[/red]")
        sys.exit(1)

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_row("State", state)
    if current.is_set:
        table.add_row("Source", current.source or "—")
        table.add_row("Title", current.display_name or "—")
        table.add_row("Path", current.path)
        if current.attribution:
            table.add_row("Credit", current.attribution)
    else:
        table.add_row("Wallpaper", "not set yet")
    _console.print(table)


@cli.command(help="Stop the daemon cleanly.")
def quit() -> None:  # noqa: A001
    _call(lambda c: c.quit(), "Daemon shutdown requested.")


# ─────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────
def _call(action, success_message: str) -> None:  # type: ignore[no-untyped-def]
    try:
        client = BackdropDBusClient()
        action(client)
    except DaemonUnreachableError as exc:
        _console.print(f"[red]{exc}[/red]")
        sys.exit(1)
    _console.print(f"[green]✓[/green] {success_message}")


def main(argv: list[str] | None = None) -> int:
    """Entry point declared in ``pyproject.toml``."""
    args = argv if argv is not None else sys.argv[1:]
    try:
        cast(click.Command, cli).main(args=args, standalone_mode=False)
    except click.exceptions.Abort:
        return 130
    except SystemExit as exc:
        return int(exc.code or 0)
    return 0

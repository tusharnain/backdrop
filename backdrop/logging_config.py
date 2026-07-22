"""Centralised logging setup for daemon, GUI, and CLI entry points.

Call :func:`configure_logging` exactly once at process start. All modules
should use ``logging.getLogger(__name__)`` — never call ``basicConfig``
themselves.
"""

from __future__ import annotations

import logging
import logging.handlers
import sys
from pathlib import Path

from rich.logging import RichHandler

_CONFIGURED = False


def configure_logging(
    *,
    level: int | str = logging.INFO,
    log_file: Path | None = None,
    use_rich_console: bool = True,
) -> None:
    """Configure the root logger.

    Idempotent — safe to call from multiple entry points but only the first
    call takes effect.

    :param level: Numeric level or level name.
    :param log_file: Optional rotating file handler destination.
    :param use_rich_console: Use Rich formatting on stderr when running
        interactively. Falls back to plain formatting when piped.
    """
    global _CONFIGURED
    if _CONFIGURED:
        return

    root = logging.getLogger()
    root.setLevel(level)
    root.handlers.clear()

    if use_rich_console and sys.stderr.isatty():
        console_handler: logging.Handler = RichHandler(
            rich_tracebacks=True,
            show_time=True,
            show_path=False,
            markup=False,
        )
        console_handler.setFormatter(logging.Formatter("%(message)s"))
    else:
        console_handler = logging.StreamHandler(sys.stderr)
        console_handler.setFormatter(
            logging.Formatter(
                fmt="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )
        )
    root.addHandler(console_handler)

    if log_file is not None:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.handlers.RotatingFileHandler(
            filename=log_file,
            maxBytes=1_000_000,
            backupCount=3,
            encoding="utf-8",
        )
        file_handler.setFormatter(
            logging.Formatter(
                fmt="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )
        )
        root.addHandler(file_handler)

    _silence_noisy_loggers()
    _CONFIGURED = True


def _silence_noisy_loggers() -> None:
    """Reduce chatter from third-party libraries at INFO level."""
    for noisy in ("httpx", "httpcore", "apscheduler", "PIL", "watchdog"):
        logging.getLogger(noisy).setLevel(logging.WARNING)

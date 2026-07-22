"""Load and persist :class:`Config` to a TOML file.

The loader is intentionally forgiving: unknown keys are ignored, missing
sections fall back to defaults, and a truly broken file is replaced with
a fresh default (the corrupt file is backed up).
"""

from __future__ import annotations

import logging
import shutil
import tomllib
from dataclasses import asdict, fields, is_dataclass
from pathlib import Path
from typing import Any

import tomli_w

from backdrop.config.paths import BackdropPaths, get_config_paths
from backdrop.config.schema import (
    Config,
    DisplayConfig,
    GeneralConfig,
    LocalFolderConfig,
    ProviderConfig,
    ScheduleConfig,
    SmartRulesConfig,
    StorageConfig,
)
from backdrop.core.enums import OrderMode, ProviderKind
from backdrop.exceptions import ConfigError

log = logging.getLogger(__name__)


class ConfigLoader:
    """Load, save, and manage the user's TOML configuration."""

    def __init__(self, paths: BackdropPaths | None = None) -> None:
        self._paths = paths or get_config_paths()

    # ─── public API ──────────────────────────────────────────

    @property
    def paths(self) -> BackdropPaths:
        return self._paths

    def load(self) -> Config:
        """Load the config, creating a default file if none exists."""
        self._paths.ensure_all()
        config_file = self._paths.config_file

        if not config_file.exists():
            log.info("No config found at %s — writing defaults.", config_file)
            default = Config()
            self.save(default)
            return default

        try:
            raw = tomllib.loads(config_file.read_text(encoding="utf-8"))
        except (OSError, tomllib.TOMLDecodeError) as exc:
            backup = config_file.with_suffix(".toml.broken")
            log.error("Config unreadable (%s). Backing up to %s.", exc, backup)
            shutil.copy2(config_file, backup)
            default = Config()
            self.save(default)
            return default

        return self._from_dict(raw)

    def save(self, config: Config) -> None:
        """Write the config atomically to disk."""
        self._paths.ensure_all()
        target = self._paths.config_file
        tmp = target.with_suffix(".toml.tmp")

        payload = self._to_dict(config)
        try:
            tmp.write_bytes(tomli_w.dumps(payload).encode("utf-8"))
            tmp.replace(target)
        except OSError as exc:  # pragma: no cover — filesystem edge case
            raise ConfigError(f"Failed to write config to {target}: {exc}") from exc

    # ─── deserialisation ─────────────────────────────────────

    def _from_dict(self, raw: dict[str, Any]) -> Config:
        general = _load_dc(GeneralConfig, raw.get("general", {}))
        schedule = _load_schedule(raw.get("schedule", {}))
        smart_rules = _load_dc(SmartRulesConfig, raw.get("smart_rules", {}))
        display = _load_dc(DisplayConfig, raw.get("display", {}))
        storage = _load_dc(StorageConfig, raw.get("storage", {}))

        folders = [
            LocalFolderConfig(
                path=Path(entry["path"]).expanduser(),
                recursive=bool(entry.get("recursive", True)),
                enabled=bool(entry.get("enabled", True)),
            )
            for entry in raw.get("folders", [])
            if "path" in entry
        ]

        providers = _load_providers(raw.get("providers", []))

        return Config(
            schema_version=int(raw.get("schema_version", 1)),
            general=general,
            schedule=schedule,
            smart_rules=smart_rules,
            display=display,
            storage=storage,
            folders=folders,
            providers=providers,
        )

    # ─── serialisation ───────────────────────────────────────

    def _to_dict(self, config: Config) -> dict[str, Any]:
        return {
            "schema_version": config.schema_version,
            "general": asdict(config.general),
            "schedule": {
                "interval_seconds": config.schedule.interval_seconds,
                "order_mode": str(config.schedule.order_mode),
                "paused": config.schedule.paused,
            },
            "smart_rules": asdict(config.smart_rules),
            "display": asdict(config.display),
            "storage": asdict(config.storage),
            "folders": [
                {
                    "path": str(folder.path),
                    "recursive": folder.recursive,
                    "enabled": folder.enabled,
                }
                for folder in config.folders
            ],
            "providers": [
                {
                    "kind": str(provider.kind),
                    "enabled": provider.enabled,
                    "api_key": provider.api_key,
                    "params": provider.params,
                }
                for provider in config.providers
            ],
        }


# ─────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────
def _load_dc[T](dataclass_type: type[T], raw: dict[str, Any]) -> T:
    """Instantiate a dataclass, keeping only known fields."""
    if not is_dataclass(dataclass_type):  # pragma: no cover
        raise TypeError(f"{dataclass_type!r} is not a dataclass")
    known = {f.name for f in fields(dataclass_type)}
    filtered = {k: v for k, v in raw.items() if k in known}
    return dataclass_type(**filtered)  # type: ignore[call-arg]


def _load_schedule(raw: dict[str, Any]) -> ScheduleConfig:
    order = raw.get("order_mode", OrderMode.RANDOM)
    try:
        order_mode = OrderMode(order) if not isinstance(order, OrderMode) else order
    except ValueError:
        log.warning("Unknown order_mode %r — falling back to RANDOM.", order)
        order_mode = OrderMode.RANDOM

    return ScheduleConfig(
        interval_seconds=int(raw.get("interval_seconds", 1800)),
        order_mode=order_mode,
        paused=bool(raw.get("paused", False)),
    )


def _load_providers(raw: list[dict[str, Any]]) -> list[ProviderConfig]:
    result: list[ProviderConfig] = []
    seen: set[ProviderKind] = set()
    for entry in raw:
        kind_raw = entry.get("kind")
        if kind_raw is None:
            continue
        try:
            kind = ProviderKind(kind_raw)
        except ValueError:
            log.warning("Unknown provider kind %r — ignoring.", kind_raw)
            continue
        if kind is ProviderKind.LOCAL or kind in seen:
            continue
        seen.add(kind)
        result.append(
            ProviderConfig(
                kind=kind,
                enabled=bool(entry.get("enabled", False)),
                api_key=entry.get("api_key"),
                params=dict(entry.get("params", {})),
            )
        )

    # Ensure every known online provider has at least a disabled entry.
    for kind in ProviderKind:
        if kind is ProviderKind.LOCAL or kind in seen:
            continue
        result.append(ProviderConfig(kind=kind))
    return result

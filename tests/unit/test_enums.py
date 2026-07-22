"""Tests for the domain enums."""

from __future__ import annotations

import pytest

from backdrop.core.enums import (
    DaemonState,
    DesktopEnvironment,
    ImageOrientation,
    OrderMode,
    ProviderKind,
)


@pytest.mark.parametrize(
    ("width", "height", "expected"),
    [
        (1920, 1080, ImageOrientation.LANDSCAPE),
        (1080, 1920, ImageOrientation.PORTRAIT),
        (1024, 1024, ImageOrientation.SQUARE),
        (1050, 1000, ImageOrientation.SQUARE),  # within 5% tolerance
        (0, 0, ImageOrientation.SQUARE),
    ],
)
def test_image_orientation_from_dimensions(width: int, height: int, expected: ImageOrientation) -> None:
    assert ImageOrientation.from_dimensions(width, height) is expected


def test_provider_kinds_have_stable_string_values() -> None:
    assert ProviderKind.LOCAL.value == "local"
    assert ProviderKind.NASA_APOD.value == "nasa_apod"


def test_order_mode_iteration() -> None:
    modes = list(OrderMode)
    assert OrderMode.SEQUENTIAL in modes
    assert OrderMode.RANDOM in modes
    assert OrderMode.SHUFFLE in modes


def test_daemon_state_values_are_lowercase_strings() -> None:
    for state in DaemonState:
        assert isinstance(state.value, str)
        assert state.value == state.value.lower()


def test_desktop_environment_unknown_present() -> None:
    assert DesktopEnvironment.UNKNOWN in DesktopEnvironment

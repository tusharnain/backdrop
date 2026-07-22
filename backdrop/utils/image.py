"""Image helpers built on Pillow."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from backdrop.core.enums import ImageOrientation


@dataclass(frozen=True, slots=True)
class ImageMetadata:
    """Basic image metadata used by history + filtering."""

    width: int
    height: int
    orientation: ImageOrientation
    format: str


def read_image_metadata(path: Path) -> ImageMetadata | None:
    """Return metadata for the image at ``path``, or ``None`` on error."""
    try:
        with Image.open(path) as img:
            width, height = img.size
            fmt = (img.format or "").lower()
    except (OSError, Image.UnidentifiedImageError):
        return None

    return ImageMetadata(
        width=width,
        height=height,
        orientation=ImageOrientation.from_dimensions(width, height),
        format=fmt,
    )

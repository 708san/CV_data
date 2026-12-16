"""Shared pixel-orientation contract for inference and rendering."""
from __future__ import annotations
from typing import Any


def oriented_rgb(image: Any):
    """Return an independent RGB image in EXIF-corrected visual orientation.

    Pillow strips the orientation tag when transposing; this avoids rotating
    again when a normalized image is passed from inference to display.
    Import Pillow only when image processing is requested.
    """
    from PIL import ImageOps
    return ImageOps.exif_transpose(image).convert("RGB")

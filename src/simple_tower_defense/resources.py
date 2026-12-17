"""Locate read-only resources in source and frozen applications."""

import sys
from pathlib import Path


def resource_root() -> Path:
    """Return the directory containing assets and data."""
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parents[2]

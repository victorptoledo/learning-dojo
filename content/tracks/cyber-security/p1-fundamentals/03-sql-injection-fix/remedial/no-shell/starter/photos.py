"""Packs folders with photos."""

import os
import subprocess
from collections.abc import Callable
from pathlib import Path


def old_archive(name: str, folder: str) -> None:
    """The old code. Do not use it."""
    os.system(f"tar -czf {name}.tar.gz {folder}")


def archive_command(name: str, folder: str) -> list[str]:
    raise NotImplementedError("todo archive_command")


def archive(name: str, folder: str, base: Path, run: Callable = subprocess.run) -> Path:
    raise NotImplementedError("todo archive")

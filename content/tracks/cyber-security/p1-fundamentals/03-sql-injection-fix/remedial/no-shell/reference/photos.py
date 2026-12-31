"""Packs folders with photos."""

import re
import subprocess
from collections.abc import Callable
from pathlib import Path

NAME = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_-]{0,39}")


def archive_command(name: str, folder: str) -> list[str]:
    return ["tar", "-czf", f"{name}.tar.gz", "--", folder]


def _check(name: str, folder: str, base: Path) -> None:
    if not NAME.fullmatch(name):
        raise ValueError("a name has 1 to 40 letters, digits, - and _")
    root = base.resolve()
    try:
        wanted = (root / folder).resolve()
        inside = root in wanted.parents and wanted.is_dir()
    except (OSError, ValueError):
        inside = False
    if not inside:
        raise ValueError("there is no such folder")


def archive(name: str, folder: str, base: Path, run: Callable = subprocess.run) -> Path:
    _check(name, folder, base)
    run(archive_command(name, folder), cwd=base, check=True)
    return base / f"{name}.tar.gz"

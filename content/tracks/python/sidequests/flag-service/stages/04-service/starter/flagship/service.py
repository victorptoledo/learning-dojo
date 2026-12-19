"""The flags over HTTP, reloaded without a restart. See README.md."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI


def create_app(path: Path, *, admin_token: str) -> FastAPI:
    raise NotImplementedError("todo: create_app")

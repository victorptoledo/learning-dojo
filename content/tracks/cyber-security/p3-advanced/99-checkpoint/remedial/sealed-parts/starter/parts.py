"""Checks packages against a lock file."""

from collections.abc import Collection
from typing import NamedTuple


class Part(NamedTuple):
    version: str
    digest: str


def read_lock(text: str) -> dict[str, Part]:
    raise NotImplementedError("todo read_lock")


def verify(lock: dict[str, Part], files: dict[str, tuple[str, bytes]]) -> list[str]:
    raise NotImplementedError("todo verify")


def look_alikes(lock: Collection[str], famous: Collection[str]) -> list[tuple[str, str]]:
    raise NotImplementedError("todo look_alikes")

"""Small tools that keep a program standing when something fails."""

from collections.abc import Callable, Iterator, Mapping, MutableMapping
from contextlib import contextmanager
from typing import Any


class SettingsError(Exception):
    """A setting is missing or has an unusable value."""


def fallback(
    value: object, *, on: type[Exception] | tuple[type[Exception], ...] = Exception
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """A decorator: return `value` when the function raises an exception matching `on`."""
    raise NotImplementedError("todo: write fallback()")


@contextmanager
def override(
    settings: MutableMapping[str, Any], key: str, value: object
) -> Iterator[MutableMapping[str, Any]]:
    """Set settings[key] to value inside the block, then restore it."""
    raise NotImplementedError("todo: write override()")
    yield settings


def read_port(settings: Mapping[str, str]) -> int:
    """The port as an int, or SettingsError chained to what went wrong."""
    raise NotImplementedError("todo: write read_port()")

"""Small tools that keep a program standing when something fails."""

import functools
from collections.abc import Callable, Iterator, Mapping, MutableMapping
from contextlib import contextmanager
from typing import Any

_MISSING = object()


class SettingsError(Exception):
    """A setting is missing or has an unusable value."""


def fallback(
    value: object, *, on: type[Exception] | tuple[type[Exception], ...] = Exception
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """A decorator: return `value` when the function raises an exception matching `on`."""

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            try:
                return func(*args, **kwargs)
            except on:
                return value

        return wrapper

    return decorator


@contextmanager
def override(
    settings: MutableMapping[str, Any], key: str, value: object
) -> Iterator[MutableMapping[str, Any]]:
    """Set settings[key] to value inside the block, then restore it."""
    old = settings.get(key, _MISSING)
    settings[key] = value
    try:
        yield settings
    finally:
        if old is _MISSING:
            settings.pop(key, None)
        else:
            settings[key] = old


def read_port(settings: Mapping[str, str]) -> int:
    """The port as an int, or SettingsError chained to what went wrong."""
    try:
        return int(settings["port"])
    except (KeyError, ValueError) as error:
        raise SettingsError("port must be set to a whole number") from error

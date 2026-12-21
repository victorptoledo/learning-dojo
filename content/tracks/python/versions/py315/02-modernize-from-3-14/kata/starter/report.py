"""A sales report for the command line, written for Python 3.14."""

from collections.abc import Iterable, Mapping
from types import MappingProxyType

DEFAULTS = MappingProxyType({"currency": "EUR", "decimals": 2, "title": "Sales"})
_MISSING = object()


def options(*layers: Mapping[str, object]) -> Mapping[str, object]:
    """The defaults, then each layer in order; later layers win."""
    merged: dict[str, object] = {}
    for layer in (DEFAULTS, *layers):
        merged.update(layer)
    return MappingProxyType(merged)


def option(settings: Mapping[str, object], key: str, default: object = _MISSING) -> object:
    """The value for key, the default if one was given, or KeyError."""
    if key in settings:
        return settings[key]
    if default is _MISSING:
        raise KeyError(f"missing option: {key}")
    return default


def all_rows(batches: Iterable[list[dict[str, object]]]) -> list[dict[str, object]]:
    """The rows of every batch, in order."""
    return [row for batch in batches for row in batch]


def total(rows: Iterable[Mapping[str, object]], settings: Mapping[str, object]) -> str:
    """The sum of the amounts, formatted with the currency and decimals of the settings."""
    amount = sum(float(row["amount"]) for row in rows)  # type: ignore[arg-type]
    return f"{amount:.{option(settings, 'decimals')}f} {option(settings, 'currency')}"


def to_json(rows: list[dict[str, object]], settings: Mapping[str, object]) -> str:
    """The report as JSON: title, rows and total."""
    import json  # here, so that --help does not pay for it

    return json.dumps({"title": option(settings, "title"), "rows": rows, "total": total(rows, settings)})

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Style:
    """How a cell looks. todo: share one instance per distinct look (see README.md)."""

    bold: bool
    color: str

"""A small app for the suite to measure. Do not change it."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Item:
    id: str
    name: str

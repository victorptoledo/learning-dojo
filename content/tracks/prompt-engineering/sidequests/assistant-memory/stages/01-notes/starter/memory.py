"""Long-term memory for an assistant: notes kept outside the context window. See README.md."""

import re
from dataclasses import dataclass
from datetime import datetime, timedelta

KINDS = {"fact": None, "preference": None, "task": timedelta(days=7)}
"""The kinds of note, and how long a note of that kind stays active (None: until replaced)."""

KEY = re.compile(r"[a-z0-9]+(?:[.-][a-z0-9]+)*")


@dataclass(frozen=True)
class Note:
    key: str
    text: str
    kind: str
    importance: int
    at: datetime
    source: str


def check(key, text, kind, importance):
    """The problems with a note's fields, in field order; empty when they are valid."""
    raise NotImplementedError("todo: write check")


class Memory:
    def remember(self, key, text, *, kind, importance, at, source):
        raise NotImplementedError("todo: write remember")

    def get(self, key, *, now):
        raise NotImplementedError("todo: write get")

    def history(self, key):
        raise NotImplementedError("todo: write history")

    def forget(self, key):
        raise NotImplementedError("todo: write forget")

    def active(self, now):
        raise NotImplementedError("todo: write active")

    def save(self, path):
        raise NotImplementedError("todo: write save")

    @classmethod
    def load(cls, path):
        raise NotImplementedError("todo: write load")

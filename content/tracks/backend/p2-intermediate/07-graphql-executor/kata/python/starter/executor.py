"""Validates and executes queries against the schema in the README, batching every level."""

from collections.abc import Sequence

from query import Field, Result
from store import Store


class Executor:
    def __init__(self, store: Store, max_depth: int) -> None:
        self._store = store
        self._max_depth = max_depth

    def execute(self, query: Sequence[Field]) -> Result:
        """The data and the field errors, or only errors when the query is not valid."""
        raise NotImplementedError("todo validate the query, then execute it")

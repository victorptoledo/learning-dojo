"""A parsed query and its result. Written for you."""

from collections.abc import Mapping
from dataclasses import dataclass, replace
from typing import Any


@dataclass(frozen=True, slots=True)
class Field:
    """One field of a query: `alias: name(args) { selection }`."""

    name: str
    args: Mapping[str, int | str]
    selection: tuple[Field, ...]
    alias: str | None = None

    @property
    def response_key(self) -> str:
        """The key of this field in the response: its alias, or its name."""
        return self.alias or self.name

    def aliased(self, alias: str) -> Field:
        return replace(self, alias=alias)


def field(name: str, *selection: Field | str, **args: int | str) -> Field:
    """`field("books", "title", first=2)` is `books(first: 2) { title }`."""
    return Field(name, args, tuple(field(s) if isinstance(s, str) else s for s in selection))


@dataclass(frozen=True, slots=True)
class GraphQLError:
    """A message and the response keys that lead to it."""

    message: str
    path: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Result:
    """`data` is None when the query is invalid."""

    data: dict[str, Any] | None
    errors: list[GraphQLError]

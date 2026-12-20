"""Immutable settings for Python 3.14, where frozendict and sentinel do not exist yet."""

from collections.abc import Iterable, Iterator, Mapping


class FrozenMap[K, V](Mapping[K, V]):
    """An immutable, hashable mapping."""

    def __init__(self, data: Mapping[K, V] | Iterable[tuple[K, V]] = (), /, **kwargs: V) -> None:
        raise NotImplementedError("todo: write FrozenMap")

    def __getitem__(self, key: K) -> V:
        raise NotImplementedError("todo: write __getitem__")

    def __iter__(self) -> Iterator[K]:
        raise NotImplementedError("todo: write __iter__")

    def __len__(self) -> int:
        raise NotImplementedError("todo: write __len__")


MISSING = None  # todo: a unique sentinel


def merge[K, V](*layers: Mapping[K, V]) -> FrozenMap[K, V]:
    """All the layers in one map; later layers win."""
    raise NotImplementedError("todo: write merge()")


def require(settings: Mapping[str, object], key: str, default: object = MISSING) -> object:
    """The value for key, the default if one was given, or KeyError."""
    raise NotImplementedError("todo: write require()")

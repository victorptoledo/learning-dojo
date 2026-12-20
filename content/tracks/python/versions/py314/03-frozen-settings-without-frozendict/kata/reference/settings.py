"""Immutable settings for Python 3.14, where frozendict and sentinel do not exist yet."""

from collections.abc import Iterable, Iterator, Mapping


class FrozenMap[K, V](Mapping[K, V]):
    """An immutable, hashable mapping."""

    __slots__ = ("_data",)

    def __init__(self, data: Mapping[K, V] | Iterable[tuple[K, V]] = (), /, **kwargs: V) -> None:
        self._data: dict[K, V] = dict(data, **kwargs)

    def __getitem__(self, key: K) -> V:
        return self._data[key]

    def __iter__(self) -> Iterator[K]:
        return iter(self._data)

    def __len__(self) -> int:
        return len(self._data)

    def __hash__(self) -> int:
        return hash(frozenset(self._data.items()))

    def __or__(self, other: Mapping[K, V]) -> "FrozenMap[K, V]":
        if not isinstance(other, Mapping):
            return NotImplemented
        return FrozenMap({**self._data, **other})

    def __repr__(self) -> str:
        return f"FrozenMap({self._data!r})"


MISSING = object()


def merge[K, V](*layers: Mapping[K, V]) -> FrozenMap[K, V]:
    """All the layers in one map; later layers win."""
    combined: dict[K, V] = {}
    for layer in layers:
        combined.update(layer)
    return FrozenMap(combined)


def require(settings: Mapping[str, object], key: str, default: object = MISSING) -> object:
    """The value for key, the default if one was given, or KeyError."""
    if key in settings:
        return settings[key]
    if default is MISSING:
        raise KeyError(f"missing setting: {key}")
    return default

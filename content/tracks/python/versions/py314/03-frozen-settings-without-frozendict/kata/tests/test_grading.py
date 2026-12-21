import ast
import functools
from collections.abc import Mapping
from pathlib import Path

import pytest

from settings import MISSING, FrozenMap, merge, require


def test_builds_from_a_dict_pairs_or_keywords():
    assert dict(FrozenMap({"a": 1})) == {"a": 1}
    assert dict(FrozenMap([("a", 1), ("b", 2)])) == {"a": 1, "b": 2}
    assert dict(FrozenMap(a=1)) == {"a": 1}
    assert dict(FrozenMap()) == {}
    assert isinstance(FrozenMap(), Mapping)


def test_copies_its_input():
    source = {"a": 1}
    frozen = FrozenMap(source)
    source["a"] = 2
    assert frozen["a"] == 1


def test_cannot_be_changed():
    frozen = FrozenMap(a=1)
    with pytest.raises(TypeError):
        frozen["a"] = 2
    with pytest.raises(TypeError):
        del frozen["a"]
    with pytest.raises(AttributeError):
        frozen.extra = 1
    assert dict(frozen) == {"a": 1}


def test_mapping_behaviour():
    frozen = FrozenMap(a=1, b=2)
    assert len(frozen) == 2
    assert "a" in frozen and "z" not in frozen
    assert frozen.get("z", 0) == 0
    assert list(frozen) == ["a", "b"]
    assert frozen == {"a": 1, "b": 2}


def test_hash_ignores_order_and_works_as_a_key():
    first = FrozenMap(a=1, b=2)
    second = FrozenMap(b=2, a=1)
    assert first == second
    assert hash(first) == hash(second)
    assert {first: "x"}[second] == "x"
    with pytest.raises(TypeError):
        hash(FrozenMap(a=[1]))


def test_can_be_cached():
    calls = []

    @functools.cache
    def connect(settings):
        calls.append(settings)
        return settings["host"]

    assert connect(FrozenMap(host="db", port=5432)) == "db"
    assert connect(FrozenMap(port=5432, host="db")) == "db"
    assert len(calls) == 1


def test_union_returns_a_new_frozen_map():
    base = FrozenMap(a=1, b=2)
    result = base | {"b": 3, "c": 4}
    assert isinstance(result, FrozenMap)
    assert dict(result) == {"a": 1, "b": 3, "c": 4}
    assert dict(base) == {"a": 1, "b": 2}


def test_repr():
    assert repr(FrozenMap(a=1)) == "FrozenMap({'a': 1})"


def test_merge_layers():
    merged = merge({"timeout": 30, "retries": 3}, {"timeout": 10}, FrozenMap(debug=True))
    assert isinstance(merged, FrozenMap)
    assert dict(merged) == {"timeout": 10, "retries": 3, "debug": True}
    assert dict(merge()) == {}


def test_require_with_sentinel():
    settings = FrozenMap(host="db", password=None)
    assert require(settings, "host") == "db"
    assert require(settings, "password") is None
    assert require(settings, "port", 5432) == 5432
    assert require(settings, "port", None) is None
    with pytest.raises(KeyError, match="port"):
        require(settings, "port")
    assert MISSING is not None


def test_structure_no_315_builtins():
    tree = ast.parse(Path("settings.py").read_text(encoding="utf-8"))
    used = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    assert "frozendict" not in used, "frozendict is Python 3.15"
    assert "sentinel" not in used, "sentinel is Python 3.15: use a unique object()"

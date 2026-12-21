import ast
import functools
import json
from collections.abc import Mapping
from pathlib import Path

import pytest

import report
from report import DEFAULTS, all_rows, option, options, to_json, total

ROWS = [{"id": 1, "amount": 10.5}, {"id": 2, "amount": 4.25}]


def tree() -> ast.Module:
    return ast.parse(Path("report.py").read_text(encoding="utf-8"))


def test_options_merge_in_order():
    merged = options({"currency": "BRL", "decimals": 1}, {"decimals": 0})
    assert dict(merged) == {"currency": "BRL", "decimals": 0, "title": "Sales"}
    assert dict(options()) == dict(DEFAULTS)
    assert isinstance(merged, Mapping)


def test_defaults_and_options_are_read_only():
    with pytest.raises(TypeError):
        DEFAULTS["currency"] = "USD"  # type: ignore[index]
    with pytest.raises(TypeError):
        options()["title"] = "x"  # type: ignore[index]


def test_option_tells_missing_from_none():
    settings = options({"note": None})
    assert option(settings, "note") is None
    assert option(settings, "absent", None) is None
    assert option(settings, "absent", 3) == 3
    with pytest.raises(KeyError, match="absent"):
        option(settings, "absent")


def test_all_rows_flattens_in_order():
    assert all_rows([[{"id": 1}], [], [{"id": 2}, {"id": 3}]]) == [{"id": 1}, {"id": 2}, {"id": 3}]
    assert all_rows([]) == []


def test_total_and_json():
    assert total(ROWS, options()) == "14.75 EUR"
    assert total(ROWS, options({"currency": "BRL", "decimals": 0})) == "15 BRL"
    data = json.loads(to_json(ROWS, options({"title": "Q4"})))
    assert data == {"title": "Q4", "rows": ROWS, "total": "14.75 EUR"}


def test_options_can_be_a_cache_key():
    @functools.cache
    def render(settings):
        return total(ROWS, settings)

    assert render(options({"decimals": 1})) == "14.8 EUR"
    assert render(options({"decimals": 1})) == "14.8 EUR"
    assert render.cache_info().hits == 1


def test_structure_lazy_import_json():
    module = tree()
    top = [node for node in module.body if isinstance(node, ast.Import) and any(a.name == "json" for a in node.names)]
    assert top and all(getattr(node, "is_lazy", 0) for node in top), "import json at the top with lazy import json"
    nested = [
        node for fn in ast.walk(module) if isinstance(fn, ast.FunctionDef)
        for node in ast.walk(fn) if isinstance(node, ast.Import)
    ]
    assert not nested, "no imports inside functions: the lazy import replaces them"


def test_structure_frozendict_and_sentinel():
    names = {node.id for node in ast.walk(tree()) if isinstance(node, ast.Name)}
    attributes = {node.attr for node in ast.walk(tree()) if isinstance(node, ast.Attribute)}
    assert "MappingProxyType" not in names | attributes, "use frozendict instead of MappingProxyType"
    assert "frozendict" in names
    assert "sentinel" in names, "use MISSING = sentinel(\"MISSING\")"
    calls = {node.func.id for node in ast.walk(tree()) if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)}
    assert "object" not in calls, "the sentinel replaces object()"
    assert repr(report.MISSING) == "MISSING"


def test_structure_unpacking_in_comprehensions():
    module = tree()
    assert any(isinstance(node, ast.DictComp) and node.value is None for node in ast.walk(module)), (
        "merge with {**layer for layer in ...}"
    )
    assert any(isinstance(node, ast.ListComp) and isinstance(node.elt, ast.Starred) for node in ast.walk(module)), (
        "flatten with [*batch for batch in ...]"
    )
    updates = [node for node in ast.walk(module) if isinstance(node, ast.Attribute) and node.attr == "update"]
    assert not updates, "the comprehension replaces the loop with update"

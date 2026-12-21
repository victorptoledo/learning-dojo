import ast
import sqlite3
from pathlib import Path

import pytest

from query import build_query


@pytest.fixture
def db():
    connection = sqlite3.connect(":memory:")
    connection.execute('CREATE TABLE "users" (id INTEGER, name TEXT, age INTEGER)')
    connection.executemany(
        'INSERT INTO "users" VALUES (?, ?, ?)',
        [(1, "Ana", 31), (2, "Bruno", 25), (3, "Carla", 40)],
    )
    yield connection
    connection.close()


def test_values_become_placeholders_in_order():
    assert build_query("SELECT * FROM users WHERE name = {name} AND age > {age}", name="Ana", age=30) == (
        "SELECT * FROM users WHERE name = ? AND age > ?",
        ("Ana", 30),
    )


def test_a_name_can_repeat():
    assert build_query("{a} + {b} - {a}", a=1, b=2) == ("? + ? - ?", (1, 2, 1))


def test_lists_expand_for_in():
    assert build_query("SELECT * FROM users WHERE id IN ({ids})", ids=[1, 3]) == (
        "SELECT * FROM users WHERE id IN (?, ?)",
        (1, 3),
    )
    assert build_query("{ids}", ids=(5,)) == ("?", (5,))
    with pytest.raises(ValueError):
        build_query("{ids}", ids=[])


def test_identifiers_are_quoted_and_checked():
    assert build_query("SELECT {column:ident} FROM {table:ident}", column="name", table="users") == (
        'SELECT "name" FROM "users"',
        (),
    )
    for bad in ["users; DROP TABLE users", 'users"', "1users", "", "na me"]:
        with pytest.raises(ValueError):
            build_query("SELECT * FROM {table:ident}", table=bad)


def test_braces_and_missing_values():
    assert build_query("SELECT '{{literal}}', {x}", x=1) == ("SELECT '{literal}', ?", (1,))
    with pytest.raises(KeyError):
        build_query("{missing}")


@pytest.mark.parametrize(
    "template",
    ["{}", "{0}", "{user.name}", "{ids[0]}", "{name!r}", "{name:>10}", "{name:raw}"],
)
def test_unsupported_fields_are_rejected(template):
    with pytest.raises(ValueError):
        build_query(template, name="x", user="x", ids=[1])


def test_injection_is_only_data(db):
    sql, params = build_query("SELECT id FROM {table:ident} WHERE name = {name}", table="users", name="x' OR '1'='1")
    assert db.execute(sql, params).fetchall() == []
    sql, params = build_query("SELECT id FROM users WHERE name = {name}", name="Ana'); DROP TABLE users; --")
    assert db.execute(sql, params).fetchall() == []
    assert db.execute("SELECT count(*) FROM users").fetchone() == (3,)


def test_queries_run_on_sqlite(db):
    sql, params = build_query(
        "SELECT {column:ident} FROM {table:ident} WHERE age >= {min_age} AND id IN ({ids}) ORDER BY id",
        column="name", table="users", min_age=30, ids=[1, 2, 3],
    )
    assert db.execute(sql, params).fetchall() == [("Ana",), ("Carla",)]


def test_structure_uses_formatter_not_template_strings():
    tree = ast.parse(Path("query.py").read_text(encoding="utf-8"))
    names = {alias.name for node in ast.walk(tree) if isinstance(node, ast.ImportFrom | ast.Import) for alias in node.names}
    modules = {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
    assert "string.templatelib" not in modules | names, "template strings are Python 3.14"
    assert "Formatter" in names or "string" in names, "split the template with string.Formatter().parse"

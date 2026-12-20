"""Stage 3 contract: SQL a model wrote is checked, limited and run read-only."""

import sqlite3

import pytest

from assistant import QueryTimeout, UnsafeSQL, check_sql, html_table, run_readonly

TABLES = {"orders", "customers"}


def unsafe(sql):
    with pytest.raises(UnsafeSQL) as e:
        check_sql(sql, TABLES)
    return str(e.value)


def test_a_plain_select_gets_a_limit():
    assert check_sql("SELECT id FROM orders", TABLES) == "SELECT id FROM orders LIMIT 100"
    assert check_sql("select id from orders;", TABLES) == "select id from orders LIMIT 100"
    assert check_sql("SELECT id FROM orders LIMIT 5", TABLES) == "SELECT id FROM orders LIMIT 5"
    assert check_sql("SELECT id FROM orders LIMIT 5000", TABLES) == "SELECT id FROM orders LIMIT 100"


def test_joins_and_ctes_are_checked_by_name():
    sql = "WITH big AS (SELECT * FROM orders WHERE total > 100) SELECT c.name FROM big JOIN customers c ON c.id = big.customer_id"
    assert check_sql(sql, TABLES).endswith("LIMIT 100")
    assert unsafe("SELECT * FROM orders JOIN users ON 1=1") == "table users is not allowed"
    assert unsafe("SELECT * FROM sqlite_master") == "table sqlite_master is not allowed"


def test_anything_but_one_select_is_refused():
    assert unsafe("DELETE FROM orders") == "only SELECT is allowed"
    assert unsafe("SELECT 1; DROP TABLE orders") == "one statement only"
    assert unsafe("WITH x AS (SELECT 1) DELETE FROM orders") == "DELETE is not allowed"
    assert unsafe("SELECT * FROM orders -- and more") == "comments are not allowed"
    assert unsafe("SELECT * FROM orders /* hidden */") == "comments are not allowed"
    assert unsafe("SELECT 'it''s") == "unterminated string"


def test_words_inside_strings_are_data():
    sql = "SELECT * FROM orders WHERE note = 'please delete; -- my order'"
    assert check_sql(sql, TABLES) == sql + " LIMIT 100"


@pytest.fixture
def db(tmp_path):
    path = tmp_path / "shop.db"
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE orders (id INTEGER, total INTEGER)")
    conn.executemany("INSERT INTO orders VALUES (?, ?)", [(1, 50), (2, 150)])
    conn.commit()
    conn.close()
    return path


def test_queries_run_read_only(db):
    assert run_readonly(db, check_sql("SELECT id FROM orders WHERE total > 100", TABLES), 1) == [(2,)]
    with pytest.raises(sqlite3.OperationalError):
        run_readonly(db, "DELETE FROM orders", 1)
    assert run_readonly(db, "SELECT count(*) FROM orders", 1) == [(2,)]


def test_a_runaway_query_is_stopped(db):
    forever = "WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM n) SELECT count(*) FROM n"
    with pytest.raises(QueryTimeout):
        run_readonly(db, forever, 0.3)


def test_results_are_escaped_for_html():
    assert html_table(["name"], [("<b>Ana</b>",), ("O'Hara & Co",)]) == (
        "<table><tr><th>name</th></tr><tr><td>&lt;b&gt;Ana&lt;/b&gt;</td></tr>"
        "<tr><td>O&#x27;Hara &amp; Co</td></tr></table>"
    )


def test_a_clamped_limit_keeps_the_strings_intact():
    sql = "SELECT * FROM orders WHERE note = 'a ''quoted'' note' LIMIT 999"
    assert check_sql(sql, TABLES) == "SELECT * FROM orders WHERE note = 'a ''quoted'' note' LIMIT 100"

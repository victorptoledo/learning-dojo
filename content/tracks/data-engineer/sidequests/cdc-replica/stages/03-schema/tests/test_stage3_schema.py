"""Stage 3 contract: schema change events add columns, in stream order, and survive a restart."""

import sqlite3

import pytest

from cdc import Applied, Replica


def change(lsn, op, key, **after):
    event = {"lsn": lsn, "op": op, "key": {"id": key}}
    if op != "d":
        event["after"] = {"id": key, "name": f"customer {key}", **after}
    return event


def schema(lsn, **add):
    return {"lsn": lsn, "op": "schema", "add": add}


def test_the_replica_starts_with_the_three_columns(replica):
    assert replica.columns() == ["name", "email", "city"]


def test_a_column_added_mid_batch_can_be_used_right_after(replica, rows):
    replica.apply([
        change(1, "c", 1, city="Faro"),
        schema(2, phone="TEXT", loyalty_points="INTEGER"),
        change(3, "c", 2, phone="+351 900", loyalty_points=40),
    ])
    assert replica.columns() == ["name", "email", "city", "phone", "loyalty_points"]
    assert rows(columns=("city", "phone", "loyalty_points")) == [(1, "Faro", None, None), (2, None, "+351 900", 40)]


def test_the_new_column_has_its_type(replica, db_path):
    replica.apply([schema(1, score="REAL")])
    with sqlite3.connect(db_path) as reader:
        types = {row[1]: row[2] for row in reader.execute("PRAGMA table_info(customers)")}
    assert types["score"] == "REAL"


def test_a_column_is_unknown_until_its_schema_event(replica, rows):
    with pytest.raises(ValueError) as error:
        replica.apply([change(1, "c", 1, phone="1"), schema(2, phone="TEXT")])
    assert str(error.value) == "event 1: unknown column phone"
    assert rows() == []
    assert replica.columns() == ["name", "email", "city"], "the failed batch added a column"


def test_a_schema_event_delivered_again_is_harmless(replica):
    replica.apply([schema(1, phone="TEXT")])
    assert replica.apply([schema(1, phone="TEXT"), change(2, "c", 1, phone="1")]) == Applied(1, 0)
    assert replica.columns() == ["name", "email", "city", "phone"]


def test_the_columns_survive_a_restart(db_path, rows):
    first = Replica(str(db_path))
    first.apply([schema(1, phone="TEXT")])
    first.close()
    second = Replica(str(db_path))
    try:
        assert second.columns() == ["name", "email", "city", "phone"]
        second.apply([change(2, "c", 1, phone="9")])
    finally:
        second.close()
    assert rows(columns=("phone",)) == [(1, "9")]


def test_an_update_without_the_new_column_clears_it(replica, rows):
    replica.apply([schema(1, phone="TEXT"), change(2, "c", 1, phone="9"), change(3, "u", 1)])
    assert rows(columns=("phone",)) == [(1, None)]


def test_a_transaction_can_use_a_column_added_before_its_commit(replica, rows):
    replica.apply([{"lsn": 1, "op": "begin", "tx": 5}, schema(2, phone="TEXT")])
    replica.apply([{**change(3, "c", 1, phone="7"), "tx": 5}, {"lsn": 4, "op": "commit", "tx": 5}])
    assert rows(columns=("phone",)) == [(1, "7")]


@pytest.mark.parametrize(
    ("event", "message"),
    [
        (schema(2), "event 2: schema change without columns"),
        ({"lsn": 2, "op": "schema"}, "event 2: schema change without columns"),
        (schema(2, Phone="TEXT"), "event 2: bad column name 'Phone'"),
        (schema(2, _lsn2="TEXT"), "event 2: bad column name '_lsn2'"),
        ({"lsn": 2, "op": "schema", "add": {"x; DROP TABLE customers": "TEXT"}},
         "event 2: bad column name 'x; DROP TABLE customers'"),
        (schema(2, phone="VARCHAR"), "event 2: bad column type 'VARCHAR'"),
        ({**schema(2, phone="TEXT"), "tx": 1}, "event 2: schema change inside a transaction"),
    ],
)
def test_bad_schema_events_reject_the_batch(replica, event, message):
    if event.get("tx"):
        replica.apply([{"lsn": 1, "op": "begin", "tx": 1}])
        batch = [event]
        message = message.replace("event 2", "event 1")
    else:
        batch = [change(1, "c", 1), event]
    with pytest.raises(ValueError) as error:
        replica.apply(batch)
    assert str(error.value) == message
    assert replica.columns() == ["name", "email", "city"]

"""Stage 1 contract: changes applied by key, newest LSN wins, deletes remembered, batches atomic."""

import pytest

from cdc import Applied, Replica


def change(lsn, op, key, **after):
    event = {"lsn": lsn, "op": op, "key": {"id": key}}
    if op != "d":
        event["after"] = {"id": key, **after}
    return event


ANA = {"name": "Ana", "email": "ana@example.com", "city": "Lisbon"}


def test_creates_updates_and_deletes_build_the_table(replica, rows):
    result = replica.apply([
        change(10, "c", 1, **ANA),
        change(11, "c", 2, name="Bea", email="bea@example.com", city="Porto"),
        change(12, "u", 1, **{**ANA, "city": "Braga"}),
        change(13, "d", 2),
    ])
    assert result == Applied(applied=4, skipped=0)
    assert rows() == [(1, "Ana", "ana@example.com", "Braga")]


def test_each_row_keeps_the_lsn_of_its_last_change(replica, rows):
    replica.apply([change(10, "c", 1, **ANA), change(15, "u", 1, **ANA), change(12, "r", 2, **ANA)])
    assert rows(columns=("_lsn",)) == [(1, 15), (2, 12)]


def test_snapshot_reads_insert_like_creates(replica, rows):
    replica.apply([change(5, "r", 7, name="Caio", email=None, city="Faro")])
    assert rows() == [(7, "Caio", None, "Faro")]


def test_a_missing_column_in_the_after_image_is_null(replica, rows):
    replica.apply([change(5, "c", 1, name="Ana")])
    assert rows() == [(1, "Ana", None, None)]


def test_a_redelivered_batch_changes_nothing(replica, rows):
    batch = [change(10, "c", 1, **ANA), change(11, "u", 1, **{**ANA, "city": "Braga"})]
    replica.apply(batch)
    assert replica.apply(batch) == Applied(applied=0, skipped=2)
    assert rows() == [(1, "Ana", "ana@example.com", "Braga")]


def test_an_older_change_arriving_late_is_skipped(replica, rows):
    replica.apply([change(20, "u", 1, **{**ANA, "city": "Braga"})])
    assert replica.apply([change(15, "u", 1, **{**ANA, "city": "Lisbon"})]) == Applied(0, 1)
    assert rows() == [(1, "Ana", "ana@example.com", "Braga")]


def test_the_same_lsn_twice_is_a_duplicate(replica):
    replica.apply([change(20, "c", 1, **ANA)])
    assert replica.apply([change(20, "u", 1, **{**ANA, "city": "Faro"})]) == Applied(0, 1)


def test_a_delete_is_remembered_so_an_old_update_cannot_bring_the_row_back(db_path, rows):
    first = Replica(str(db_path))
    first.apply([change(10, "c", 1, **ANA), change(30, "d", 1)])
    first.close()

    reopened = Replica(str(db_path))
    try:
        assert reopened.apply([change(20, "u", 1, **ANA)]) == Applied(0, 1)
        assert rows() == []
        assert reopened.apply([change(31, "c", 1, **ANA)]) == Applied(1, 0)
        assert rows() == [(1, "Ana", "ana@example.com", "Lisbon")]
    finally:
        reopened.close()


def test_deleting_a_row_that_is_not_there_is_fine(replica, rows):
    assert replica.apply([change(3, "d", 9)]) == Applied(1, 0)
    assert replica.apply([change(2, "c", 9, **ANA)]) == Applied(0, 1)
    assert rows() == []


def test_the_replica_survives_a_reopen(db_path, rows):
    first = Replica(str(db_path))
    first.apply([change(10, "c", 1, **ANA)])
    first.close()
    again = Replica(str(db_path))
    again.apply([change(11, "c", 2, **ANA)])
    again.close()
    assert [row[0] for row in rows()] == [1, 2]


@pytest.mark.parametrize(
    ("event", "message"),
    [
        ({"op": "c", "key": {"id": 1}, "after": {}}, "event 2: lsn must be a positive integer"),
        ({"lsn": 0, "op": "c", "key": {"id": 1}, "after": {}}, "event 2: lsn must be a positive integer"),
        ({"lsn": "9", "op": "c", "key": {"id": 1}, "after": {}}, "event 2: lsn must be a positive integer"),
        ({"lsn": 9, "op": "x", "key": {"id": 1}}, "event 2: unknown op 'x'"),
        ({"lsn": 9, "op": "u", "key": {}, "after": {}}, "event 2: missing key"),
        ({"lsn": 9, "op": "u", "key": {"id": "1"}, "after": {}}, "event 2: missing key"),
        ({"lsn": 9, "op": "u", "key": {"id": 1}}, "event 2: missing after"),
        ({"lsn": 9, "op": "u", "key": {"id": 1}, "after": {"phone": "1"}}, "event 2: unknown column phone"),
        ("not an event", "event 2: not an object"),
    ],
)
def test_a_bad_event_rejects_the_whole_batch(replica, rows, event, message):
    with pytest.raises(ValueError) as error:
        replica.apply([change(1, "c", 1, **ANA), event])
    assert str(error.value) == message
    assert rows() == []


def test_a_failing_batch_leaves_the_earlier_batches(replica, rows):
    replica.apply([change(1, "c", 1, **ANA)])
    with pytest.raises(ValueError):
        replica.apply([change(2, "c", 2, **ANA), {"lsn": 3, "op": "?"}])
    assert [row[0] for row in rows()] == [1]


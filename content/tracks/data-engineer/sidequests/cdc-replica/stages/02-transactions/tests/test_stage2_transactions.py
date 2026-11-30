"""Stage 2 contract: changes of a transaction appear together at its commit, and the checkpoint says where to resume."""

import pytest

from cdc import Applied, Replica


def change(lsn, op, key, tx=None, **after):
    event = {"lsn": lsn, "op": op, "key": {"id": key}}
    if tx is not None:
        event["tx"] = tx
    if op != "d":
        event["after"] = {"id": key, "name": f"customer {key}", "email": None, "city": None, **after}
    return event


def marker(lsn, op, tx):
    return {"lsn": lsn, "op": op, "tx": tx}


def ids(rows):
    return [row[0] for row in rows()]


def test_a_transaction_is_applied_at_its_commit(replica, rows):
    assert replica.apply([marker(10, "begin", 7), change(11, "c", 1, tx=7), change(12, "c", 2, tx=7)]) == Applied(0, 0)
    assert ids(rows) == []
    assert replica.apply([marker(13, "commit", 7)]) == Applied(2, 0)
    assert ids(rows) == [1, 2]


def test_a_rolled_back_transaction_leaves_no_trace(replica, rows):
    replica.apply([marker(10, "begin", 7), change(11, "c", 1, tx=7), marker(12, "rollback", 7), change(13, "c", 2)])
    assert ids(rows) == [2]


def test_interleaved_transactions_each_wait_for_their_own_commit(replica, rows):
    replica.apply([
        marker(10, "begin", 1),
        change(11, "c", 1, tx=1),
        marker(12, "begin", 2),
        change(13, "c", 2, tx=2),
        marker(14, "commit", 2),
    ])
    assert ids(rows) == [2]
    replica.apply([change(15, "u", 1, tx=1, city="Faro"), marker(16, "commit", 1)])
    assert rows() == [(1, "customer 1", None, "Faro"), (2, "customer 2", None, None)]


def test_changes_outside_transactions_apply_at_once(replica, rows):
    replica.apply([marker(10, "begin", 1), change(11, "c", 1, tx=1), change(12, "c", 2)])
    assert ids(rows) == [2]


def test_the_checkpoint_follows_the_last_event_when_nothing_is_open(replica):
    assert replica.checkpoint() == 0
    replica.apply([change(5, "c", 1), marker(6, "begin", 1), change(7, "c", 2, tx=1), marker(8, "commit", 1)])
    assert replica.checkpoint() == 8


def test_the_checkpoint_stays_before_the_oldest_open_transaction(replica):
    replica.apply([change(5, "c", 1), marker(10, "begin", 1), change(11, "c", 2, tx=1), marker(12, "begin", 2)])
    assert replica.checkpoint() == 9
    replica.apply([marker(13, "commit", 2), change(14, "c", 3)])
    assert replica.checkpoint() == 9
    replica.apply([marker(15, "commit", 1)])
    assert replica.checkpoint() == 15


def test_the_checkpoint_never_goes_back(replica):
    replica.apply([change(20, "c", 1)])
    replica.apply([change(12, "c", 2)])
    assert replica.checkpoint() == 20


def test_a_restart_resumes_from_the_checkpoint_and_ends_the_same(db_path, rows):
    stream = [
        change(1, "c", 1),
        marker(2, "begin", 9),
        change(3, "u", 1, tx=9, city="Faro"),
        change(4, "c", 2, tx=9),
        change(5, "c", 3),
        marker(6, "commit", 9),
        change(7, "d", 3),
    ]
    first = Replica(str(db_path))
    first.apply(stream[:5])  # the transaction is still open when the consumer crashes
    resume = first.checkpoint()
    first.close()
    assert resume == 1

    second = Replica(str(db_path))
    try:
        assert second.checkpoint() == 1
        second.apply(event for event in stream if event["lsn"] > resume)
        assert second.checkpoint() == 7
    finally:
        second.close()
    assert rows() == [(1, "customer 1", None, "Faro"), (2, "customer 2", None, None)]


def test_a_committed_transaction_delivered_again_is_skipped(replica):
    batch = [marker(10, "begin", 4), change(11, "c", 1, tx=4), marker(12, "commit", 4)]
    replica.apply(batch)
    assert replica.apply(batch) == Applied(0, 1)


@pytest.mark.parametrize(
    ("events", "message"),
    [
        ([change(1, "c", 1, tx=3)], "event 2: transaction 3 not begun"),
        ([marker(1, "commit", 3)], "event 2: transaction 3 not begun"),
        ([marker(1, "begin", 3), marker(2, "rollback", 3), marker(3, "commit", 3)], "event 4: transaction 3 not begun"),
        ([marker(1, "begin", 3), marker(2, "begin", 3)], "event 3: transaction 3 already begun"),
        ([{"lsn": 1, "op": "begin"}], "event 2: begin without tx"),
    ],
)
def test_transaction_mistakes_reject_the_batch(replica, rows, events, message):
    with pytest.raises(ValueError) as error:
        replica.apply([change(1, "c", 9), *events])
    assert str(error.value) == message
    assert ids(rows) == []


def test_a_rejected_batch_does_not_touch_the_open_transactions(replica, rows):
    replica.apply([marker(10, "begin", 1), change(11, "c", 1, tx=1)])
    with pytest.raises(ValueError):
        replica.apply([marker(12, "commit", 1), {"lsn": 13, "op": "?"}])
    replica.apply([marker(12, "commit", 1)])
    assert ids(rows) == [1]


def test_a_transaction_open_across_a_batch_survives_a_failed_batch(replica, rows):
    replica.apply([marker(10, "begin", 1)])
    with pytest.raises(ValueError):
        replica.apply([change(11, "c", 1, tx=1), change(12, "c", 2, tx=2)])
    replica.apply([change(11, "c", 1, tx=1), marker(13, "commit", 1)])
    assert ids(rows) == [1]

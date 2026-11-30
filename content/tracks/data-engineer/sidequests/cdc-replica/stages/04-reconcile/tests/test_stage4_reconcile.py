"""Stage 4 contract: compare the replica with the source and produce the events that repair it."""

from cdc import Applied, Diff


def customer(key, name, email=None, city=None, **extra):
    return {"id": key, "name": name, "email": email, "city": city, **extra}


def seed(replica, *customers, lsn=1):
    replica.apply([{"lsn": lsn + i, "op": "c", "key": {"id": c["id"]}, "after": c} for i, c in enumerate(customers)])


def test_an_identical_replica_has_no_differences(replica):
    seed(replica, customer(1, "Ana"), customer(2, "Bea", city="Porto"))
    assert replica.reconcile([customer(2, "Bea", city="Porto"), customer(1, "Ana")]) == Diff([], [], [])


def test_missing_extra_and_changed_rows_are_listed_by_id(replica):
    seed(replica, customer(1, "Ana"), customer(2, "Bea"), customer(5, "Eva"), customer(9, "Ivo"), customer(4, "Dan"))
    source = [
        customer(9, "Ivo", city="Faro"),
        customer(1, "Ana"),
        customer(7, "Gil"),
        customer(3, "Caio"),
        customer(4, "Dan", email="dan@example.com"),
    ]
    assert replica.reconcile(source) == Diff(missing=[3, 7], extra=[2, 5], changed=[4, 9])


def test_null_and_empty_text_are_different(replica):
    seed(replica, customer(1, "Ana", email=None))
    assert replica.reconcile([customer(1, "Ana", email="")]).changed == [1]


def test_added_columns_are_compared_and_a_source_row_without_them_means_null(replica):
    replica.apply([{"lsn": 1, "op": "schema", "add": {"phone": "TEXT"}}])
    seed(replica, customer(1, "Ana", phone="1"), customer(2, "Bea"), lsn=2)
    assert replica.reconcile([customer(1, "Ana", phone="2"), {"id": 2, "name": "Bea"}]) == Diff([], [], [1])


def test_source_columns_the_replica_does_not_have_are_ignored(replica):
    seed(replica, customer(1, "Ana"))
    assert replica.reconcile([customer(1, "Ana", created_at="2026-01-01")]) == Diff([], [], [])


def test_repair_events_bring_the_replica_back_in_line(replica, rows):
    seed(replica, customer(1, "Ana"), customer(2, "Bea"), customer(4, "Dan"))
    source = [customer(1, "Ana", city="Braga"), customer(3, "Caio"), customer(4, "Dan")]
    events = replica.repair_events(source, lsn=500)
    assert events == [
        {"lsn": 500, "op": "r", "key": {"id": 1}, "after": {"name": "Ana", "email": None, "city": "Braga"}},
        {"lsn": 500, "op": "r", "key": {"id": 3}, "after": {"name": "Caio", "email": None, "city": None}},
        {"lsn": 500, "op": "d", "key": {"id": 2}},
    ]
    assert replica.apply(events) == Applied(3, 0)
    assert replica.reconcile(source) == Diff([], [], [])
    assert rows() == [(1, "Ana", None, "Braga"), (3, "Caio", None, None), (4, "Dan", None, None)]


def test_a_repair_with_an_old_lsn_is_skipped_rather_than_overwriting_newer_changes(replica):
    seed(replica, customer(1, "Ana"), lsn=100)
    events = replica.repair_events([customer(1, "Ana", city="Faro")], lsn=50)
    assert replica.apply(events) == Applied(0, 1)


def test_nothing_to_repair_means_no_events(replica):
    seed(replica, customer(1, "Ana"))
    assert replica.repair_events([customer(1, "Ana")], lsn=9) == []

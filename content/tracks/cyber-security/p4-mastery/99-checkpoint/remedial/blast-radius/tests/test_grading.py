import random
from datetime import UTC, datetime, timedelta, timezone

from blast import Event, Report, report, stolen_sessions

START = datetime(2030, 11, 12, tzinfo=UTC)


def at(minutes):
    return START + timedelta(minutes=minutes)


def events(text):
    """"5 a read customer/1; 6 a create_session b" """
    result = []
    for part in text.split("; "):
        minute, session, action, target = part.split()
        result.append(Event(at(int(minute)), session, action, target))
    return result


def test_from_session_to_session():
    log = events("5 a create_session b; 7 b create_session c; 3 a create_session old; 6 x create_session y; 9 c create_session d")
    expected = {"a": at(4), "b": at(5), "c": at(7), "d": at(9)}
    for seed in range(5):
        random.Random(seed).shuffle(log)
        assert stolen_sessions(log, "a", at(4)) == expected


def test_only_after_it_was_stolen():
    log = events("5 b create_session c; 6 a create_session b; 7 b create_session d")
    assert stolen_sessions(log, "a", at(0)) == {"a": at(0), "b": at(6), "d": at(7)}
    assert stolen_sessions(events("4 a create_session b"), "a", at(4)) == {"a": at(4), "b": at(4)}
    assert stolen_sessions([], "a", at(4)) == {"a": at(4)}


def test_the_earlier_way_counts():
    log = events("9 a create_session c; 5 a create_session b; 6 b create_session c; 7 c create_session a")
    assert stolen_sessions(log, "a", at(1)) == {"a": at(1), "b": at(5), "c": at(6)}


def test_a_report():
    log = events(
        "1 a read customer/1; 2 a read customer/20; 3 a change customer/3; 4 a create_session b; 3 b read customer/99;"
        " 5 b read customer/100; 6 b change invoice/7; 6 z read customer/50; 7 b change customer/20; 8 b read customer/8; 2 a login x"
    )
    assert report(log, "a", since=at(2), until=at(7)) == Report(["a", "b"], [3, 20, 100], [3, 20], at(7) + timedelta(hours=72))


def test_after_the_end_nothing_counts():
    log = events("5 a create_session b; 6 b read customer/1")
    assert report(log, "a", at(0), at(4)) == Report(["a"], [], [], None)
    assert report(log, "a", at(0), at(5)) == Report(["a", "b"], [], [], None)


def test_only_real_customers():
    log = events("5 a read customer/x; 5 a read customer/1/notes; 5 a read my/customer/2; 5 a read customer/007")
    assert report(log, "a", at(0), at(9)).read == [7]


def test_different_time_zones():
    tokyo = timezone(timedelta(hours=9))
    log = [Event(datetime(2030, 11, 12, 9, 5, tzinfo=tokyo), "a", "read", "customer/1")]
    assert report(log, "a", at(4), at(6)).read == [1]
    assert report(log, "a", at(6), at(9)).read == []

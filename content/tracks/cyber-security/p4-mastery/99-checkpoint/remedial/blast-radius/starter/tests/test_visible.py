from datetime import UTC, datetime

from blast import Event, report


def test_two_customers():
    def at(hour):
        return datetime(2030, 11, 12, hour, tzinfo=UTC)

    events = [
        Event(at(8), "s1", "read", "customer/1"),
        Event(at(10), "s1", "read", "customer/17"),
        Event(at(11), "s1", "change", "customer/4"),
        Event(at(11), "s2", "read", "customer/5"),
    ]
    result = report(events, "s1", since=at(9), until=at(12))
    assert result.read == [4, 17]
    assert result.changed == [4]

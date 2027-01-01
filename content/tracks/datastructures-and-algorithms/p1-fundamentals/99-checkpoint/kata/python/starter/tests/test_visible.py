from event_window import EventWindow


def test_the_example_of_the_readme():
    window = EventWindow(1_000)
    window.record(100, "ada", 30)
    window.record(400, "bob", 90)
    window.record(900, "ada", 50)
    assert window.count() == 3
    assert window.distinct_users() == 2
    assert window.max_latency() == 90
    window.advance_to(1_400)
    assert window.count() == 1
    assert window.max_latency() == 50

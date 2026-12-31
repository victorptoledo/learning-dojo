import gc
import tracemalloc
import weakref

import pytest
from leaks import Bus, Point, longest_line


class Log:
    def __init__(self, name, heard):
        self.name = name
        self.heard = heard

    def notify(self, message):
        self.heard.append((self.name, message))


@pytest.fixture
def no_collector():
    gc.collect()
    gc.disable()
    yield
    gc.enable()


def test_a_point_is_still_a_mutable_value():
    point = Point(1, 2)
    point.x = 5
    assert point == Point(5, 2)
    assert not hasattr(point, "__dict__")


def test_the_longest_line(tmp_path):
    path = tmp_path / "text.txt"
    path.write_text("ab\nabcd\n\nabc", encoding="utf-8")
    assert longest_line(path) == 4
    path.write_text("abcdef", encoding="utf-8")
    assert longest_line(path) == 6
    path.write_text("abc  \nab\n", encoding="utf-8")
    assert longest_line(path) == 5


def test_an_empty_file(tmp_path):
    path = tmp_path / "text.txt"
    path.touch()
    assert longest_line(path) == 0


def test_a_large_file_is_streamed(tmp_path):
    path = tmp_path / "large.txt"
    path.write_text(("x" * 99 + "\n") * 100_000, encoding="utf-8")
    tracemalloc.start()
    try:
        assert longest_line(path) == 99
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert peak < 1_000_000


def test_listeners_are_called_in_order():
    heard = []
    first, second = Log("first", heard), Log("second", heard)
    bus = Bus()
    bus.subscribe(first)
    bus.subscribe(second)
    assert bus.publish("hi") == 2
    assert heard == [("first", "hi"), ("second", "hi")]


def test_the_bus_does_not_keep_a_listener_alive(no_collector):
    listener = Log("gone", [])
    watch = weakref.ref(listener)
    bus = Bus()
    bus.subscribe(listener)
    bus.publish("hi")
    del listener
    assert watch() is None


def test_publish_goes_on_without_the_dead_listeners(no_collector):
    heard = []
    gone, stays = Log("gone", heard), Log("stays", heard)
    bus = Bus()
    bus.subscribe(gone)
    bus.subscribe(stays)
    del gone
    assert bus.publish("hi") == 1
    assert heard == [("stays", "hi")]


def test_an_empty_bus():
    assert Bus().publish("hi") == 0

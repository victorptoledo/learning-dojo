import pytest
from leaks import Bus, Point


def test_a_point_has_no_dict():
    point = Point(1, 2)
    with pytest.raises(AttributeError):
        point.z = 3


def test_publish_reaches_a_listener():
    class Log:
        def __init__(self):
            self.heard = []

        def notify(self, message):
            self.heard.append(message)

    bus, log = Bus(), Log()
    bus.subscribe(log)
    assert bus.publish("hi") == 1
    assert log.heard == ["hi"]

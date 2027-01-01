from fake_clock import FakeClock
from timeline_service import TimelineService


def test_a_follower_sees_a_new_post():
    timelines = TimelineService(1000, 800, FakeClock())
    timelines.follow("ada", "linus")
    post = timelines.post("linus")
    assert timelines.timeline("ada", 20) == [post]

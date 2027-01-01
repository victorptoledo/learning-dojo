import pytest
from fake_clock import FakeClock
from post import Post
from timeline_service import TimelineService

clock = FakeClock()


def service(threshold: int, inbox_size: int = 100, **followers: str) -> TimelineService:
    """A service where each author (a keyword) is followed by these users, separated by spaces."""
    timelines = TimelineService(threshold, inbox_size, clock)
    for author, names in followers.items():
        for name in names.split():
            timelines.follow(name, author)
    return timelines


def later(timelines: TimelineService, author: str) -> Post:
    clock.advance(seconds=1)
    return timelines.post(author)


def test_a_normal_post_is_pushed_once_per_follower():
    timelines = service(10, linus="ada grace")
    post = later(timelines, "linus")
    assert post == Post(1, "linus", clock())
    assert timelines.inbox_writes() == 2
    assert timelines.timeline("ada", 10) == [post]
    assert timelines.timeline("grace", 10) == [post]
    assert timelines.timeline("linus", 10) == [], "your own posts are not in your timeline"


def test_a_celebrity_post_is_pulled_not_pushed():
    timelines = service(3, star=" ".join(f"fan{i}" for i in range(500)))
    post = later(timelines, "star")
    assert timelines.inbox_writes() == 0, "a celebrity post must not fan out"
    assert timelines.timeline("fan7", 10) == [post]
    assert timelines.timeline("fan499", 10) == [post]


def test_pushed_and_pulled_posts_are_merged_newest_first():
    timelines = service(2, star="ada bob", linus="ada")
    p1, p2, p3, p4 = [later(timelines, author) for author in ("linus", "star", "linus", "star")]
    assert timelines.timeline("ada", 10) == [p4, p3, p2, p1]
    assert timelines.timeline("ada", 2) == [p4, p3]
    assert timelines.timeline("ada", 0) == []


def test_posts_at_the_same_instant_are_ordered_by_id():
    timelines = service(2, star="ada bob", linus="ada")
    a, b, c = [timelines.post(author) for author in ("linus", "star", "linus")]
    assert timelines.timeline("ada", 10) == [c, b, a]


def test_unfollowing_hides_pushed_and_pulled_posts_at_read_time():
    timelines = service(2, star="ada bob", linus="ada")
    later(timelines, "linus")
    later(timelines, "star")
    writes = timelines.inbox_writes()
    timelines.unfollow("ada", "linus")
    timelines.unfollow("ada", "star")
    assert timelines.timeline("ada", 10) == []
    assert timelines.inbox_writes() == writes, "unfollowing rewrites nothing"
    timelines.follow("ada", "linus")
    assert len(timelines.timeline("ada", 10)) == 1, "what is still in the inbox shows again"


def test_inboxes_keep_only_the_newest_posts():
    timelines = service(10, 3, linus="ada")
    for _ in range(5):
        later(timelines, "linus")
    assert [post.id for post in timelines.timeline("ada", 10)] == [5, 4, 3]


def test_an_author_crossing_the_threshold_appears_once_per_post():
    timelines = service(3, rising="ada bob")
    before = later(timelines, "rising")
    timelines.follow("cid", "rising")
    after = later(timelines, "rising")
    assert timelines.inbox_writes() == 2, "only the first post was pushed"
    assert timelines.timeline("ada", 10) == [after, before]
    assert timelines.timeline("cid", 10) == [after], "cid followed after the pushed post"
    timelines.unfollow("cid", "rising")
    timelines.unfollow("bob", "rising")
    last = later(timelines, "rising")
    assert timelines.timeline("ada", 10) == [last, after, before], "pulled posts stay visible"


def test_following_does_not_backfill_pushed_posts_but_shows_pulled_ones():
    timelines = service(2, star="x y")
    later(timelines, "quiet")
    star_post = later(timelines, "star")
    timelines.follow("ada", "quiet")
    timelines.follow("ada", "star")
    assert timelines.timeline("ada", 10) == [star_post]


def test_the_pull_reads_the_newest_posts():
    timelines = service(1, star="ada")
    for _ in range(50):
        later(timelines, "star")
    assert [post.id for post in timelines.timeline("ada", 3)] == [50, 49, 48]


def test_invalid_calls_are_refused():
    for threshold, inbox_size in [(0, 10), (10, 0)]:
        with pytest.raises(ValueError):
            TimelineService(threshold, inbox_size, clock)
    timelines = service(10, linus="ada")
    with pytest.raises(ValueError):
        timelines.follow("ada", "ada")
    with pytest.raises(ValueError):
        timelines.timeline("ada", -1)
    timelines.follow("ada", "linus")
    assert timelines.followers("linus") == 1
    timelines.unfollow("ada", "nobody")
    assert timelines.followers("nobody") == 0

from collections.abc import Callable
from datetime import datetime

from post import Post


class TimelineService:
    """Home timelines with hybrid fan-out: push for normal authors, pull for celebrities."""

    def __init__(
        self, celebrity_threshold: int, inbox_size: int, now: Callable[[], datetime]
    ) -> None:
        raise NotImplementedError("todo service")

    def follow(self, follower: str, followee: str) -> None:
        raise NotImplementedError("todo follow")

    def unfollow(self, follower: str, followee: str) -> None:
        raise NotImplementedError("todo unfollow")

    def followers(self, user: str) -> int:
        """The current number of followers."""
        raise NotImplementedError("todo followers")

    def post(self, author: str) -> Post:
        """Pushes to follower inboxes, or keeps a celebrity's post for pulling."""
        raise NotImplementedError("todo post")

    def timeline(self, user: str, limit: int) -> list[Post]:
        """The newest posts of the accounts the user currently follows."""
        raise NotImplementedError("todo timeline")

    def inbox_writes(self) -> int:
        """Inbox insertions done by fan-out so far."""
        raise NotImplementedError("todo inbox writes")

from collections import defaultdict, deque
from collections.abc import Callable
from datetime import datetime

from post import Post


class TimelineService:
    """Home timelines with hybrid fan-out: push for normal authors, pull for celebrities."""

    def __init__(
        self, celebrity_threshold: int, inbox_size: int, now: Callable[[], datetime]
    ) -> None:
        if celebrity_threshold < 1 or inbox_size < 1:
            raise ValueError("threshold and inbox size must be at least 1")
        self._threshold = celebrity_threshold
        self._now = now
        self._followers: defaultdict[str, set[str]] = defaultdict(set)
        self._following: defaultdict[str, set[str]] = defaultdict(set)
        self._inboxes: defaultdict[str, deque[Post]] = defaultdict(lambda: deque(maxlen=inbox_size))
        self._pulled: defaultdict[str, list[Post]] = defaultdict(list)
        self._last_id = 0
        self._inbox_writes = 0

    def follow(self, follower: str, followee: str) -> None:
        if follower == followee:
            raise ValueError("you cannot follow yourself")
        self._followers[followee].add(follower)
        self._following[follower].add(followee)

    def unfollow(self, follower: str, followee: str) -> None:
        self._followers[followee].discard(follower)
        self._following[follower].discard(followee)

    def followers(self, user: str) -> int:
        """The current number of followers."""
        return len(self._followers.get(user, ()))

    def post(self, author: str) -> Post:
        """Pushes to follower inboxes, or keeps a celebrity's post for pulling."""
        self._last_id += 1
        post = Post(self._last_id, author, self._now())
        audience = self._followers.get(author, ())
        if len(audience) >= self._threshold:
            self._pulled[author].append(post)
            return post
        for follower in audience:
            self._inboxes[follower].append(post)
            self._inbox_writes += 1
        return post

    def timeline(self, user: str, limit: int) -> list[Post]:
        """The newest posts of the accounts the user currently follows."""
        if limit < 0:
            raise ValueError("limit cannot be negative")
        if limit == 0:
            return []
        followees = self._following.get(user, set())
        candidates = [post for post in self._inboxes.get(user, ()) if post.author in followees]
        for followee in followees:
            candidates += self._pulled.get(followee, [])[-limit:]
        candidates.sort(key=lambda post: (post.at, post.id), reverse=True)
        return candidates[:limit]

    def inbox_writes(self) -> int:
        """Inbox insertions done by fan-out so far."""
        return self._inbox_writes

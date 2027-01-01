from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class Post:
    """A post: ids grow with every post, `at` comes from the service's clock."""

    id: int
    author: str
    at: datetime

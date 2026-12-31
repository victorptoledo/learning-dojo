"""An in-memory articles API that answers with the right status codes; see the README."""

from http_messages import Request, Response


class ArticlesApi:
    def seed(self, article_id: int, title: str) -> None:
        """Stores an article directly, as version 1, for tests and seed data."""
        raise NotImplementedError("todo ")

    def handle(self, request: Request) -> Response:
        raise NotImplementedError("todo follow the table of the README from top to bottom")

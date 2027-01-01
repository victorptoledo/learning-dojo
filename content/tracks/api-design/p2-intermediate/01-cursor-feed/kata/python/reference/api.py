"""GET /events, newest first."""

import heapq
from datetime import datetime

from cursor import Cursor
from events import CamelModel, Event, EventStore, InvalidParameter
from fastapi import FastAPI, Request, Response
from problems import add_problem_handlers


class FeedPage(CamelModel):
    """One page of the feed; `next_cursor` is None on the last page."""

    data: list[Event]
    next_cursor: str | None


def create_app(store: EventStore) -> FastAPI:
    app = FastAPI()
    add_problem_handlers(app)

    @app.get("/events")
    def events(
        request: Request,
        response: Response,
        type: str | None = None,
        cursor: str | None = None,
        limit: int = 20,
    ) -> FeedPage:
        if not 1 <= limit <= 100:
            raise InvalidParameter("limit", "limit must be between 1 and 100")
        after = None if cursor is None else Cursor.decode(cursor, type)
        matching = [
            event
            for event in store.all()
            if type in (None, event.type)
            and (after is None or _position(event) < (after.occurred_at, after.id))
        ]
        # One more than asked tells whether another page exists.
        window = heapq.nlargest(limit + 1, matching, key=_position)
        data = window[:limit]
        if len(window) <= limit:
            return FeedPage(data=data, next_cursor=None)
        next_cursor = Cursor.after(data[-1], type).encode()
        url = request.url.include_query_params(cursor=next_cursor)
        response.headers["Link"] = f'<{url}>; rel="next"'
        return FeedPage(data=data, next_cursor=next_cursor)

    return app


def _position(event: Event) -> tuple[datetime, int]:
    """The place of an event in the feed: the newest has the largest."""
    return event.occurred_at, event.id

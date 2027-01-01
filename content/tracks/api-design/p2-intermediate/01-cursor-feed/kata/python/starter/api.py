"""GET /events, newest first."""

from events import CamelModel, Event, EventStore
from fastapi import FastAPI
from problems import add_problem_handlers


class FeedPage(CamelModel):
    """One page of the feed; `next_cursor` is None on the last page."""

    data: list[Event]
    next_cursor: str | None


def create_app(store: EventStore) -> FastAPI:
    # TODO: replace the offset with an opaque cursor, and add the Link header.
    app = FastAPI()
    add_problem_handlers(app)

    @app.get("/events")
    def events(type: str | None = None, offset: int = 0, limit: int = 20) -> FeedPage:
        matching = [event for event in store.all() if type in (None, event.type)]
        matching.sort(key=lambda event: (event.occurred_at, event.id), reverse=True)
        end = offset + limit
        more = end < len(matching)
        return FeedPage(data=matching[offset:end], next_cursor=str(end) if more else None)

    return app

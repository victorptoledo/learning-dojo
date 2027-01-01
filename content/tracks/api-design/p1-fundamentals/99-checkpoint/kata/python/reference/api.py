"""The orders collection, one order, and the cancellation of an order."""

import operator

from fastapi import FastAPI, Request, Response
from orders import (
    CamelModel,
    InvalidParameter,
    Order,
    OrderRequest,
    OrderStatus,
    OrderStore,
)
from problems import add_problem_handlers

MAX_SIZE = 100
SORTABLE = {"id": "id", "createdAt": "created_at", "totalCents": "total_cents"}


class OrderPage(CamelModel):
    """One page of a filtered, sorted orders collection."""

    items: list[Order]
    page: int
    size: int
    total_items: int
    total_pages: int


def create_app(store: OrderStore) -> FastAPI:
    app = FastAPI()
    add_problem_handlers(app)

    @app.get("/orders")
    def list_orders(
        request: Request,
        response: Response,
        status: str | None = None,
        customer: str | None = None,
        sort: str = "id",
        page: int = 1,
        size: int = 10,
    ) -> OrderPage:
        if page < 1:
            raise InvalidParameter("page", "page must be at least 1")
        if not 1 <= size <= MAX_SIZE:
            raise InvalidParameter("size", f"size must be between 1 and {MAX_SIZE}")
        if status is not None and status not in OrderStatus:
            allowed = ", ".join(OrderStatus)
            raise InvalidParameter("status", f"status {status!r} is not one of {allowed}")
        matching = _sorted(
            [
                order
                for order in store.all()
                if status in (None, order.status) and customer in (None, order.customer)
            ],
            sort,
        )
        total_pages = (len(matching) + size - 1) // size
        response.headers["Link"] = _links(request, page, total_pages)
        return OrderPage(
            items=matching[(page - 1) * size : page * size],
            page=page,
            size=size,
            total_items=len(matching),
            total_pages=total_pages,
        )

    @app.get("/orders/{order_id}")
    def get_order(order_id: int) -> Order:
        return store.find(order_id)

    @app.post("/orders", status_code=201)
    def place_order(body: OrderRequest, request: Request, response: Response) -> Order:
        order = store.place(body)
        response.headers["Location"] = str(request.url_for("get_order", order_id=order.id))
        return order

    @app.post("/orders/{order_id}/cancellation")
    def cancel_order(order_id: int) -> Order:
        return store.cancel(order_id)

    return app


def _sorted(orders: list[Order], sort: str) -> list[Order]:
    """`totalCents,-id` is ascending total, then descending id."""
    result = sorted(orders, key=lambda order: order.id)
    for key in reversed(sort.split(",")):
        name = key.removeprefix("-")
        if name not in SORTABLE:
            allowed = ", ".join(sorted(SORTABLE))
            raise InvalidParameter("sort", f"sort field {name!r} is not one of {allowed}")
        # The sort is stable: the keys to the right are already in place.
        result.sort(key=operator.attrgetter(SORTABLE[name]), reverse=key.startswith("-"))
    return result


def _links(request: Request, page: int, total_pages: int) -> str:
    last = max(total_pages, 1)
    pages = {"first": 1}
    if page > 1:
        pages["prev"] = min(page - 1, last)
    if page < total_pages:
        pages["next"] = page + 1
    pages["last"] = last
    return ", ".join(
        f'<{request.url.include_query_params(page=number)}>; rel="{rel}"'
        for rel, number in pages.items()
    )

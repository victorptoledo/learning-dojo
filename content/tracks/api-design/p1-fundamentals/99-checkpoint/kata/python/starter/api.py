"""The orders collection, one order, and the cancellation of an order."""

from fastapi import FastAPI
from orders import OrderStore


def create_app(store: OrderStore) -> FastAPI:
    raise NotImplementedError("todo ")

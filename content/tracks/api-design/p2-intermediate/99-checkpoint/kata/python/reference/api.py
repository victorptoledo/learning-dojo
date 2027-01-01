"""The customers API."""

import v1
import v2
from customers import CustomerStore
from fastapi import FastAPI
from problems import add_problem_handlers


def create_app(store: CustomerStore) -> FastAPI:
    app = FastAPI()
    add_problem_handlers(app)
    app.include_router(v1.router(store))
    app.include_router(v2.router(store))
    return app

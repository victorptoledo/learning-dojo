"""The HTTP side of the issue tracker."""

from fastapi import FastAPI
from problems import add_problem_handlers
from tracker import Tracker


def create_app(tracker: Tracker) -> FastAPI:
    app = FastAPI()
    add_problem_handlers(app)
    # TODO: add the five endpoints of the README.

    return app

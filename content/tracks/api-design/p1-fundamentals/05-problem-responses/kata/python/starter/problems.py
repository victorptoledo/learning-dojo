"""Turns every error into an RFC 9457 problem detail."""

from fastapi import FastAPI

TYPES = "https://api.dojo.example/problems/"


def add_problem_handlers(app: FastAPI) -> None:
    """Makes the app answer every error as `application/problem+json`."""
    raise NotImplementedError("todo register one handler per kind of error; see the README")

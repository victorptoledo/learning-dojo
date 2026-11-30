"""Routing over models passed in. See README.md.

A model is a function `model(system: str, user: str) -> str`.
"""

from dataclasses import dataclass

ROUTER_SYSTEM = (
    "You route customer requests. Answer with exactly one <route>NAME</route> tag "
    "naming one of these routes:"
)
RETRY_NOTE = "Your last answer had no valid <route> tag. Answer with exactly one <route>NAME</route> tag."


@dataclass(frozen=True)
class Routed:
    route: str
    attempts: int
    fallback: bool


def router_prompt(request, routes):
    raise NotImplementedError("todo: write router_prompt")


def route(model, request, routes, fallback="general"):
    raise NotImplementedError("todo: write route")

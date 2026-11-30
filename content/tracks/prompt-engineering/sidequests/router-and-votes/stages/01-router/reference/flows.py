"""Routing over models passed in. See README.md.

A model is a function `model(system: str, user: str) -> str`.
"""

import html
import re
from dataclasses import dataclass

ROUTER_SYSTEM = (
    "You route customer requests. Answer with exactly one <route>NAME</route> tag "
    "naming one of these routes:"
)
RETRY_NOTE = "Your last answer had no valid <route> tag. Answer with exactly one <route>NAME</route> tag."
ROUTE_TAG = re.compile(r"<route>\s*([a-z0-9_-]+)\s*</route>")


def escape(text):
    return html.escape(text, quote=False)


@dataclass(frozen=True)
class Routed:
    route: str
    attempts: int
    fallback: bool


def router_prompt(request, routes):
    lines = [f'<route name="{name}">{escape(description)}</route>' for name, description in routes.items()]
    return ROUTER_SYSTEM + "\n" + "\n".join(lines), f"<request>{escape(request)}</request>"


def route(model, request, routes, fallback="general"):
    if fallback not in routes:
        raise ValueError(f"fallback route {fallback!r} is not a route")
    system, user = router_prompt(request, routes)
    for attempt in (1, 2):
        match = ROUTE_TAG.search(model(system, user))
        if match and match.group(1) in routes:
            return Routed(match.group(1), attempt, False)
        user = user + "\n" + RETRY_NOTE
    return Routed(fallback, 2, True)

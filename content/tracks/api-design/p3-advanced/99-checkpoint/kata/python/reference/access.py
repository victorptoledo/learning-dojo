"""Who is calling, and how often: the key check, authentication and the rate limit run in a
middleware, in that order, and then the scope in a dependency of the endpoint."""

import threading
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Annotated

from fastapi import Depends, FastAPI, Request, Response
from problems import InsufficientScope, problem
from services import Partner, Partners, Ticker

CAPACITY = 10
FULL = CAPACITY * 1000
POLICY = f'"default";q={CAPACITY};w={CAPACITY}'


@dataclass(frozen=True)
class Decision:
    """The outcome of one request. Tokens are counted in thousandths, so that time in milliseconds
    refills them exactly."""

    allowed: bool
    left: int

    @property
    def header(self) -> str:
        return f'"default";r={self.left // 1000};t={_ceil_seconds(FULL - self.left)}'

    @property
    def retry_after(self) -> int:
        return max(1, _ceil_seconds(1000 - self.left))


def _ceil_seconds(thousandths: int) -> int:
    return -(-thousandths // 1000)


class RateLimiter:
    """A token bucket per partner: 10 tokens, refilled continuously at one per second."""

    def __init__(self, ticker: Ticker) -> None:
        self._ticker = ticker
        self._buckets: dict[str, tuple[int, datetime]] = {}
        self._lock = threading.Lock()

    def take(self, partner_id: str) -> Decision:
        now = self._ticker.now
        with self._lock:
            left, at = self._buckets.get(partner_id, (FULL, now))
            left = min(FULL, left + (now - at) // timedelta(milliseconds=1))
            allowed = left >= 1000
            if allowed:
                left -= 1000
            self._buckets[partner_id] = (left, now)
            return Decision(allowed, left)


def add_partner_access(app: FastAPI, partners: Partners, limiter: RateLimiter) -> None:
    @app.middleware("http")
    async def check(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        if "apiKey" in request.query_params:
            detail = "send the API key in the Authorization header, never in the URL"
            return problem(400, "key-in-query", "API key in the query string", detail)
        scheme, _, key = request.headers.get("Authorization", "").partition(" ")
        partner = partners.authenticate(key.strip()) if scheme == "Bearer" else None
        if partner is None:
            detail = "a valid API key is required: Authorization: Bearer <key>"
            headers = {"WWW-Authenticate": 'Bearer error="invalid_token"'}
            return problem(401, "unauthorized", "Unauthorized", detail, headers)
        decision = limiter.take(partner.id)
        if decision.allowed:
            request.state.partner = partner
            response = await call_next(request)
        else:
            detail = "this API key may send 10 requests in a burst, refilled at one per second"
            headers = {"Retry-After": str(decision.retry_after)}
            response = problem(429, "rate-limited", "Too many requests", detail, headers)
        response.headers["RateLimit-Policy"] = POLICY
        response.headers["RateLimit"] = decision.header
        return response


def scoped(scope: str) -> Callable[[Request], Partner]:
    """A dependency: the partner of the request, which must have the scope."""

    def partner_with_scope(request: Request) -> Partner:
        partner: Partner = request.state.partner
        if scope not in partner.scopes:
            raise InsufficientScope(scope)
        return partner

    return partner_with_scope


Reader = Annotated[Partner, Depends(scoped("exports:read"))]
Writer = Annotated[Partner, Depends(scoped("exports:write"))]

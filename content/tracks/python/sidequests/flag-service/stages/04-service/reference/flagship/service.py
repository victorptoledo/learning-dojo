"""The flags over HTTP, reloaded without a restart."""

from __future__ import annotations

import hashlib
import hmac
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, Header, Request, Response
from fastapi.responses import JSONResponse

from flagship.config import ConfigError, load_flags
from flagship.rules import Context, Decision, Flag, evaluate


@dataclass(frozen=True, slots=True)
class Snapshot:
    flags: dict[str, Flag]
    etag: str


def _read(path: Path) -> Snapshot:
    data = path.read_bytes()
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as error:
        raise ConfigError(["file: not UTF-8"]) from error
    flags = load_flags(text)
    return Snapshot(flags, '"' + hashlib.sha256(data).hexdigest()[:16] + '"')


def _context(request: Request) -> Context:
    context: Context = {}
    for name, value in request.query_params.items():
        digits = value.lstrip("-")
        number = name != "user" and digits.isdigit() and digits.isascii()
        context[name] = int(value) if number else value
    return context


def _body(decision: Decision) -> dict[str, object]:
    return {"key": decision.key, "variant": decision.variant, "value": decision.value,
            "reason": decision.reason}


def create_app(path: Path, *, admin_token: str) -> FastAPI:
    if not admin_token:
        raise ValueError("admin_token must not be empty")

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.snapshot = _read(path)
        yield

    app = FastAPI(title="flagship", lifespan=lifespan)

    def current() -> Snapshot:
        snapshot: Snapshot = app.state.snapshot
        return snapshot

    @app.get("/flags")
    def all_flags(request: Request) -> dict[str, object]:
        context = _context(request)
        flags = current().flags
        return {key: _body(evaluate(flags[key], context)) for key in sorted(flags)}

    @app.get("/flags/{key}")
    def one_flag(key: str, request: Request) -> Response:
        flags = current().flags
        if key not in flags:
            return JSONResponse({"detail": "unknown flag"}, status_code=404)
        return JSONResponse(_body(evaluate(flags[key], _context(request))))

    @app.get("/config")
    def config(
        if_none_match: Annotated[str | None, Header()] = None,
    ) -> Response:
        snapshot = current()
        headers = {"ETag": snapshot.etag, "Cache-Control": "no-cache"}
        if if_none_match is not None and snapshot.etag in [
            tag.strip() for tag in if_none_match.split(",")
        ]:
            return Response(status_code=304, headers=headers)
        return JSONResponse({"flags": sorted(snapshot.flags)}, headers=headers)

    @app.post("/admin/reload")
    def reload(authorization: Annotated[str | None, Header()] = None) -> Response:
        expected = f"Bearer {admin_token}".encode()
        if authorization is None or not hmac.compare_digest(authorization.encode(), expected):
            return JSONResponse({"detail": "unauthorized"}, status_code=401,
                                headers={"WWW-Authenticate": "Bearer"})
        try:
            snapshot = _read(path)
        except ConfigError as error:
            return JSONResponse({"detail": "invalid flags", "problems": error.problems},
                                status_code=422)
        except OSError:
            return JSONResponse({"detail": "cannot read the flags file"}, status_code=503)
        changed = snapshot.etag != current().etag
        app.state.snapshot = snapshot
        return JSONResponse({"flags": len(snapshot.flags), "changed": changed})

    return app

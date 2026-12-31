"""A small service: settings, logging and two endpoints."""

import json
import logging
import secrets
from collections.abc import Callable, Mapping
from typing import Annotated, Literal

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, SecretStr, ValidationError


class SettingsError(ValueError):
    """The environment does not describe usable settings."""


class Settings(BaseModel):
    """The configuration; the aliases are the environment variables."""

    api_token: SecretStr = Field(alias="API_TOKEN", min_length=1)
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = Field("INFO", alias="LOG_LEVEL")


def load_settings(env: Mapping[str, str]) -> Settings:
    """Settings from the environment, or a SettingsError that names every bad variable."""
    try:
        return Settings.model_validate(dict(env))
    except ValidationError as error:
        names = sorted({str(problem["loc"][0]) for problem in error.errors()})
    # Raised outside the except block: Pydantic's message repeats the values, and an error
    # raised inside it would keep that message as its context.
    raise SettingsError(f"invalid settings: {', '.join(names)}")


class JsonFormatter(logging.Formatter):
    """One JSON object per line."""

    def format(self, record: logging.LogRecord) -> str:
        entry = {
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            entry["exc"] = self.formatException(record.exc_info)
        return json.dumps(entry, ensure_ascii=False)


def create_app(settings: Settings, check: Callable[[], bool]) -> FastAPI:
    """The app with GET /health and GET /ping."""
    app = FastAPI()
    expected = f"Bearer {settings.api_token.get_secret_value()}".encode()

    @app.get("/health")
    def health() -> JSONResponse:
        try:
            healthy = check()
        except Exception:
            healthy = False
        if healthy:
            return JSONResponse({"status": "ok"})
        return JSONResponse({"status": "unavailable"}, status_code=503)

    @app.get("/ping")
    def ping(authorization: Annotated[str, Header()] = "") -> dict[str, str]:
        if not secrets.compare_digest(authorization.encode(), expected):
            raise HTTPException(status_code=401, detail="invalid token")
        return {"reply": "pong"}

    return app

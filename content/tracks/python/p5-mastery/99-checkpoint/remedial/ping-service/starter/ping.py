"""A small service: settings, logging and two endpoints."""

import logging
from collections.abc import Callable, Mapping
from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel, Field, SecretStr


class SettingsError(ValueError):
    """The environment does not describe usable settings."""


class Settings(BaseModel):
    """The configuration; the aliases are the environment variables."""

    api_token: SecretStr = Field(alias="API_TOKEN", min_length=1)
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = Field("INFO", alias="LOG_LEVEL")


def load_settings(env: Mapping[str, str]) -> Settings:
    """Settings from the environment, or a SettingsError that names every bad variable."""
    raise NotImplementedError("todo: write load_settings()")


class JsonFormatter(logging.Formatter):
    """One JSON object per line."""

    def format(self, record: logging.LogRecord) -> str:
        raise NotImplementedError("todo: write format()")


def create_app(settings: Settings, check: Callable[[], bool]) -> FastAPI:
    """The app with GET /health and GET /ping."""
    raise NotImplementedError("todo: write create_app()")

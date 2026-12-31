import json
import logging
import sys

import pytest
from fastapi.testclient import TestClient
from ping import JsonFormatter, SettingsError, create_app, load_settings

ENV = {"API_TOKEN": "s3cret", "LOG_LEVEL": "DEBUG"}


def client(check=lambda: True):
    return TestClient(create_app(load_settings(ENV), check))


def record(message, *args, exc_info=None):
    return logging.LogRecord("ping", logging.WARNING, __file__, 1, message, args, exc_info)


def test_the_token_never_shows():
    settings = load_settings(ENV)
    assert settings.log_level == "DEBUG"
    assert "s3cret" not in repr(settings) + str(settings)


@pytest.mark.parametrize(
    ("env", "names"),
    [
        ({}, "API_TOKEN"),
        ({"API_TOKEN": ""}, "API_TOKEN"),
        ({"API_TOKEN": "s3cret", "LOG_LEVEL": "loud"}, "LOG_LEVEL"),
        ({"LOG_LEVEL": "loud"}, "API_TOKEN, LOG_LEVEL"),
    ],
)
def test_every_bad_variable_is_named(env, names):
    with pytest.raises(SettingsError) as caught:
        load_settings(env)
    assert str(caught.value) == f"invalid settings: {names}"


def test_the_error_does_not_show_the_values():
    with pytest.raises(SettingsError) as caught:
        load_settings({"LOG_LEVEL": "loud-secret"})
    error = caught.value
    assert error.__cause__ is None
    assert error.__context__ is None or error.__suppress_context__


def test_a_record_is_one_line_of_json():
    line = JsonFormatter().format(record("hello %s\nbye", "Zoë"))
    assert "\n" not in line
    assert json.loads(line) == {"level": "WARNING", "logger": "ping", "message": "hello Zoë\nbye"}


def test_a_record_with_a_traceback():
    try:
        raise KeyError("lost")
    except KeyError:
        line = JsonFormatter().format(record("failed", exc_info=sys.exc_info()))
    assert "\n" not in line
    entry = json.loads(line)
    assert entry["exc"].startswith("Traceback")
    assert "KeyError: 'lost'" in entry["exc"]


def test_health_when_it_works():
    response = client().get("/health")
    assert (response.status_code, response.json()) == (200, {"status": "ok"})


def broken():
    raise ConnectionError("database down")


@pytest.mark.parametrize("check", [lambda: False, broken])
def test_health_when_it_does_not(check):
    response = client(check).get("/health")
    assert (response.status_code, response.json()) == (503, {"status": "unavailable"})


def test_ping_with_the_token():
    response = client().get("/ping", headers={"Authorization": "Bearer s3cret"})
    assert (response.status_code, response.json()) == (200, {"reply": "pong"})


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer other"}, {"Authorization": "s3cret"}])
def test_ping_without_the_right_token(headers):
    response = client().get("/ping", headers=headers)
    assert (response.status_code, response.json()) == (401, {"detail": "invalid token"})

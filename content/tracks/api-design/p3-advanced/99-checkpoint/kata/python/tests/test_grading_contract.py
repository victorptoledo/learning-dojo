"""The OpenAPI contract describes what the API does."""

import json
from pathlib import Path
from typing import Any

import pytest

ROOT = json.loads((Path(__file__).parent.parent / "openapi.json").read_text(encoding="utf-8"))
OPERATIONS = [
    ("/exports", "post", "exports:write"),
    ("/exports/{exportId}", "get", "exports:read"),
]


def deref(node: Any) -> Any:
    """The node itself, or what its local $ref points at."""
    while isinstance(node, dict) and "$ref" in node:
        target = ROOT
        for token in node["$ref"].removeprefix("#/").split("/"):
            key = token.replace("~1", "/").replace("~0", "~")
            assert key in target, f"the reference {node['$ref']} points at nothing"
            target = target[key]
        node = target
    return node


def at(node: Any, *path: str) -> Any:
    """The node at this path, through references."""
    for key in path:
        node = deref(node)
        assert key in node, f"{key} is missing in {' > '.join(path)}"
        node = node[key]
    return deref(node)


def test_the_contract_keeps_what_was_reviewed():
    assert ROOT["openapi"].startswith("3.1")
    assert "Location" in at(ROOT, "paths", "/exports", "post", "responses", "202", "headers")
    assert at(ROOT, "paths", "/exports/{exportId}", "get", "responses", "404")
    assert at(ROOT, "components", "securitySchemes", "partnerKey")["scheme"] == "bearer"


@pytest.mark.parametrize(("path", "method", "scope"), OPERATIONS)
def test_each_operation_requires_its_scope(path, method, scope):
    security = at(ROOT, "paths", path, method, "security")
    assert any(scope in requirement.get("partnerKey", []) for requirement in security)


@pytest.mark.parametrize(("path", "method", "scope"), OPERATIONS)
def test_each_operation_documents_401_403_and_429_as_problems(path, method, scope):
    responses = at(ROOT, "paths", path, method, "responses")
    for code in ("401", "403", "429"):
        assert "application/problem+json" in at(responses, code, "content")
    for name in ("Retry-After", "RateLimit", "RateLimit-Policy"):
        assert name in at(responses, "429", "headers")


def test_the_202_tells_clients_when_to_poll():
    assert "Retry-After" in at(ROOT, "paths", "/exports", "post", "responses", "202", "headers")


def test_the_webhook_is_part_of_the_contract():
    webhook = at(ROOT, "webhooks", "exportFinished", "post")
    parameters = [deref(parameter) for parameter in at(webhook, "parameters")]
    required = {
        parameter["name"].lower()
        for parameter in parameters
        if parameter.get("in") == "header" and parameter.get("required") is True
    }
    assert required >= {"webhook-id", "webhook-timestamp", "webhook-signature"}
    assert "application/json" in at(webhook, "requestBody", "content")

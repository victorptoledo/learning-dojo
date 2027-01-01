"""Checks an OpenAPI document against the company's API style guide (see README.md)."""

import json
import re
from collections.abc import Iterator
from typing import Any

from finding import Finding

METHODS = ("get", "put", "post", "delete", "options", "head", "patch", "trace")
VERBS = {"get", "list", "fetch", "create", "add", "update", "delete", "remove"}
PROBLEM_JSON = "application/problem+json"

type Json = dict[str, Any]


def lint(text: str) -> list[Finding]:
    """Every finding in the document, sorted by pointer, then rule, then message."""
    document: Json = json.loads(text)
    findings = [*_check_root(document), *_check_schemas(document)]
    operation_ids: set[str] = set()
    for path, item in document.get("paths", {}).items():
        findings += _check_path(path)
        for method in METHODS:
            if method in item:
                pointer = f"/paths/{_escape(path)}/{method}"
                operation = item[method]
                parameters = item.get("parameters", []) + operation.get("parameters", [])
                findings += _check_parameters(path, pointer, parameters)
                findings += _check_operation(document, method, pointer, operation, operation_ids)
    return sorted(findings, key=lambda finding: (finding.pointer, finding.rule, finding.message))


def _check_root(document: Json) -> Iterator[Finding]:
    version = document.get("openapi", "nothing")
    if not re.fullmatch(r"3\.[12]\.\d+", version):
        message = f"openapi must be 3.1.x or 3.2.x, got {version}"
        yield Finding("openapi-version", "/openapi", message)
    if not document.get("info", {}).get("contact", {}).get("email", "").strip():
        yield Finding("info-contact", "/info", "info.contact.email is required")


def _check_path(path: str) -> Iterator[Finding]:
    pointer = f"/paths/{_escape(path)}"
    if path != "/" and path.endswith("/"):
        yield Finding("path-kebab-case", pointer, "path ends with a slash")
    for segment in path.split("/"):
        if not segment or segment.startswith("{"):
            continue
        if not re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", segment):
            message = f"segment {segment} is not lowercase kebab-case"
            yield Finding("path-kebab-case", pointer, message)
        word = re.match("[a-z]*", segment)[0]
        if word in VERBS:
            advice = "let the HTTP method say what happens"
            message = f"segment {segment} starts with the verb {word}: {advice}"
            yield Finding("path-no-verbs", pointer, message)


def _check_parameters(path: str, pointer: str, parameters: list[Json]) -> Iterator[Finding]:
    declared = {
        parameter.get("name")
        for parameter in parameters
        if parameter.get("in") == "path" and parameter.get("required") is True
    }
    for name in re.findall(r"\{([^}]+)\}", path):
        if name not in declared:
            message = f"path parameter {name} is not declared as a required path parameter"
            yield Finding("path-params-defined", pointer, message)


def _check_operation(
    document: Json, method: str, pointer: str, operation: Json, operation_ids: set[str]
) -> Iterator[Finding]:
    operation_id = operation.get("operationId")
    if operation_id is None:
        yield Finding("operation-id", pointer, "missing operationId")
    elif operation_id in operation_ids:
        yield Finding("operation-id", pointer, f"duplicate operationId {operation_id}")
    else:
        operation_ids.add(operation_id)
    if method == "get" and "requestBody" in operation:
        message = "a GET must not have a request body"
        yield Finding("no-get-body", f"{pointer}/requestBody", message)
    if "security" not in operation and not document.get("security"):
        message = "no security requirement: declare one, or security: [] for a public operation"
        yield Finding("security-defined", pointer, message)
    responses = operation.get("responses", {})
    if not any(re.fullmatch(r"2(\d\d|XX)", code) for code in responses):
        yield Finding("success-response", f"{pointer}/responses", "no 2xx response")
    for code, response in responses.items():
        content = response.get("content")
        if re.match("[45]|default$", code) and content and PROBLEM_JSON not in content:
            message = f"error responses must use {PROBLEM_JSON}"
            yield Finding("problem-json", f"{pointer}/responses/{_escape(code)}", message)


def _check_schemas(document: Json) -> Iterator[Finding]:
    for name, schema in document.get("components", {}).get("schemas", {}).items():
        for name_of_property in schema.get("properties", {}):
            if not re.fullmatch("[a-z][a-zA-Z0-9]*", name_of_property):
                pointer = (
                    f"/components/schemas/{_escape(name)}/properties/{_escape(name_of_property)}"
                )
                message = f"property {name_of_property} is not camelCase"
                yield Finding("schema-camel-case", pointer, message)


def _escape(token: str) -> str:
    """RFC 6901: "~" becomes "~0" and "/" becomes "~1"."""
    return token.replace("~", "~0").replace("/", "~1")

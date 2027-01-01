import json
from typing import Any

import pytest
from linter import lint

NO_SECURITY = "no security requirement: declare one, or security: [] for a public operation"
PROBLEM = {"application/problem+json": {"schema": {"type": "object"}}}
JSON = {"application/json": {"schema": {"type": "object"}}}
LINE_ITEM = "/orders/{orderId}/line-items/{lineId}"


@pytest.fixture
def document() -> dict[str, Any]:
    """Follows the guide; every test breaks one thing."""
    return {
        "openapi": "3.2.0",
        "info": {
            "title": "Orders",
            "version": "2.0.0",
            "contact": {"name": "Orders team", "email": "orders-team@example.com"},
        },
        "security": [{"bearer": ["orders:read"]}],
        "paths": {
            "/orders": {
                "get": {
                    "operationId": "listOrders",
                    "parameters": [{"name": "cursor", "in": "query"}],
                    "responses": {
                        "200": {"description": "A page of orders"},
                        "default": {"description": "An error", "content": PROBLEM},
                    },
                },
                "post": {
                    "operationId": "placeOrder",
                    "requestBody": {"content": JSON},
                    "responses": {
                        "201": {"description": "Placed"},
                        "422": {"description": "Rejected", "content": PROBLEM},
                    },
                },
            },
            LINE_ITEM: {
                "parameters": [{"name": "orderId", "in": "path", "required": True}],
                "get": {
                    "operationId": "getLineItem",
                    "parameters": [{"name": "lineId", "in": "path", "required": True}],
                    "responses": {
                        "2XX": {"description": "The line item"},
                        "404": {"description": "No such line item"},
                    },
                },
            },
            "/health": {
                "get": {
                    "operationId": "health",
                    "security": [],
                    "responses": {"204": {"description": "Healthy"}},
                }
            },
        },
        "components": {
            "schemas": {
                "Order": {
                    "properties": {
                        "id": {"type": "string"},
                        "createdAt": {"type": "string"},
                        "totalCents": {"type": "integer"},
                    }
                }
            }
        },
    }


def findings(document):
    return [(f.rule, f.pointer, f.message) for f in lint(json.dumps(document))]


def rename(mapping, old, new):
    mapping[new] = mapping.pop(old)


def test_a_document_that_follows_the_guide_has_no_findings(document):
    assert findings(document) == []


def test_openapi_must_be_3_1_or_3_2(document):
    wrong = "openapi must be 3.1.x or 3.2.x, got "
    document["openapi"] = "3.1.1"
    assert findings(document) == []
    document["openapi"] = "3.0.3"
    assert findings(document) == [("openapi-version", "/openapi", wrong + "3.0.3")]
    del document["openapi"]
    assert findings(document) == [("openapi-version", "/openapi", wrong + "nothing")]


def test_the_owner_must_be_reachable(document):
    expected = [("info-contact", "/info", "info.contact.email is required")]
    document["info"]["contact"]["email"] = " "
    assert findings(document) == expected
    del document["info"]["contact"]
    assert findings(document) == expected


def test_paths_are_lowercase_kebab_case_without_a_trailing_slash(document):
    rename(document["paths"], LINE_ITEM, "/orders/{orderId}/lineItems/{lineId}")
    rename(document["paths"], "/health", "/health/")
    assert findings(document) == [
        ("path-kebab-case", "/paths/~1health~1", "path ends with a slash"),
        (
            "path-kebab-case",
            "/paths/~1orders~1{orderId}~1lineItems~1{lineId}",
            "segment lineItems is not lowercase kebab-case",
        ),
    ]


def test_paths_do_not_contain_verbs(document):
    rename(document["paths"], "/orders", "/get-orders")
    message = "segment get-orders starts with the verb get: let the HTTP method say what happens"
    assert findings(document) == [("path-no-verbs", "/paths/~1get-orders", message)]
    rename(document["paths"], "/get-orders", "/addresses")
    assert findings(document) == []


def test_every_template_variable_is_a_declared_required_path_parameter(document):
    del document["paths"][LINE_ITEM]["get"]["parameters"][0]["required"]
    assert findings(document) == [
        (
            "path-params-defined",
            "/paths/~1orders~1{orderId}~1line-items~1{lineId}/get",
            "path parameter lineId is not declared as a required path parameter",
        )
    ]


def test_operation_ids_exist_and_are_unique(document):
    document["paths"]["/orders"]["post"]["operationId"] = "listOrders"
    del document["paths"]["/health"]["get"]["operationId"]
    assert findings(document) == [
        ("operation-id", "/paths/~1health/get", "missing operationId"),
        ("operation-id", "/paths/~1orders/post", "duplicate operationId listOrders"),
    ]


def test_every_operation_has_a_success_response(document):
    rename(document["paths"]["/health"]["get"]["responses"], "204", "503")
    pointer = "/paths/~1health/get/responses"
    assert findings(document) == [("success-response", pointer, "no 2xx response")]


def test_error_responses_with_a_body_are_problem_details(document):
    document["paths"]["/orders"]["post"]["responses"]["422"]["content"] = JSON
    pointer = "/paths/~1orders/post/responses/422"
    message = "error responses must use application/problem+json"
    assert findings(document) == [("problem-json", pointer, message)]


def test_a_get_has_no_request_body(document):
    document["paths"]["/health"]["get"]["requestBody"] = {"content": JSON}
    pointer = "/paths/~1health/get/requestBody"
    assert findings(document) == [("no-get-body", pointer, "a GET must not have a request body")]


def test_operations_need_security_unless_they_say_they_are_public(document):
    expected = [
        ("security-defined", "/paths/~1orders/get", NO_SECURITY),
        ("security-defined", "/paths/~1orders/post", NO_SECURITY),
        (
            "security-defined",
            "/paths/~1orders~1{orderId}~1line-items~1{lineId}/get",
            NO_SECURITY,
        ),
    ]
    document["security"] = []
    assert findings(document) == expected
    del document["security"]
    assert findings(document) == expected


def test_schema_properties_are_camel_case(document):
    rename(document["components"]["schemas"]["Order"]["properties"], "createdAt", "created~at")
    pointer = "/components/schemas/Order/properties/created~0at"
    message = "property created~at is not camelCase"
    assert findings(document) == [("schema-camel-case", pointer, message)]


def test_a_legacy_document_gets_every_finding_sorted_by_pointer_then_rule():
    legacy = {
        "openapi": "3.0.3",
        "info": {"title": "Legacy orders", "version": "1"},
        "paths": {
            "/getOrders": {
                "post": {"operationId": "listOrders", "responses": {"200": {"description": "ok"}}}
            },
            "/orders/{id}/": {
                "get": {
                    "operationId": "listOrders",
                    "requestBody": {"content": JSON},
                    "responses": {"404": {"description": "missing", "content": JSON}},
                }
            },
            "/order_items": {
                "get": {
                    "operationId": "listItems",
                    "security": [],
                    "responses": {"204": {"description": "none"}},
                }
            },
        },
        "components": {
            "schemas": {"Order": {"properties": {"id": {}, "created_at": {}, "TotalCents": {}}}}
        },
    }
    order = "/paths/~1orders~1{id}~1"
    verb = "segment getOrders starts with the verb get: let the HTTP method say what happens"
    undeclared = "path parameter id is not declared as a required path parameter"
    schema = "/components/schemas/Order/properties"
    assert findings(legacy) == [
        ("schema-camel-case", f"{schema}/TotalCents", "property TotalCents is not camelCase"),
        ("schema-camel-case", f"{schema}/created_at", "property created_at is not camelCase"),
        ("info-contact", "/info", "info.contact.email is required"),
        ("openapi-version", "/openapi", "openapi must be 3.1.x or 3.2.x, got 3.0.3"),
        (
            "path-kebab-case",
            "/paths/~1getOrders",
            "segment getOrders is not lowercase kebab-case",
        ),
        ("path-no-verbs", "/paths/~1getOrders", verb),
        ("security-defined", "/paths/~1getOrders/post", NO_SECURITY),
        (
            "path-kebab-case",
            "/paths/~1order_items",
            "segment order_items is not lowercase kebab-case",
        ),
        ("path-kebab-case", order, "path ends with a slash"),
        ("operation-id", f"{order}/get", "duplicate operationId listOrders"),
        ("path-params-defined", f"{order}/get", undeclared),
        ("security-defined", f"{order}/get", NO_SECURITY),
        ("no-get-body", f"{order}/get/requestBody", "a GET must not have a request body"),
        ("success-response", f"{order}/get/responses", "no 2xx response"),
        (
            "problem-json",
            f"{order}/get/responses/404",
            "error responses must use application/problem+json",
        ),
    ]

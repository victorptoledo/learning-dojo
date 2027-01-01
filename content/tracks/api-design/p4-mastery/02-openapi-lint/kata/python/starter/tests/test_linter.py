import json

from finding import Finding
from linter import lint


def clean() -> dict:
    """A document that follows the guide."""
    return {
        "openapi": "3.1.1",
        "info": {"title": "Orders", "version": "1.4.0", "contact": {"email": "o@example.com"}},
        "security": [{"bearer": ["orders:read"]}],
        "paths": {
            "/orders/{orderId}": {
                "get": {
                    "operationId": "getOrder",
                    "parameters": [{"name": "orderId", "in": "path", "required": True}],
                    "responses": {
                        "200": {"description": "The order"},
                        "404": {"content": {"application/problem+json": {}}},
                    },
                }
            }
        },
    }


def test_a_document_that_follows_the_guide_has_no_findings():
    assert lint(json.dumps(clean())) == []


def test_an_operation_without_an_operation_id_is_reported():
    document = clean()
    del document["paths"]["/orders/{orderId}"]["get"]["operationId"]
    pointer = "/paths/~1orders~1{orderId}/get"
    assert lint(json.dumps(document)) == [Finding("operation-id", pointer, "missing operationId")]

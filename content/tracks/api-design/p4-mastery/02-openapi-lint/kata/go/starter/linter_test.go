package lint_test

import (
	"strings"
	"testing"

	"dojo/lint"
)

// A document that follows the guide.
const visibleDocument = `{
  "openapi": "3.1.1",
  "info": { "title": "Orders", "version": "1.4.0", "contact": { "email": "orders-team@example.com" } },
  "security": [{ "bearer": ["orders:read"] }],
  "paths": {
    "/orders/{orderId}": {
      "get": {
        "operationId": "getOrder",
        "parameters": [{ "name": "orderId", "in": "path", "required": true }],
        "responses": {
          "200": { "description": "The order" },
          "404": { "content": { "application/problem+json": {} } }
        }
      }
    }
  }
}`

func TestTheVisibleDocumentFollowsTheGuide(t *testing.T) {
	findings, err := lint.Lint([]byte(visibleDocument))
	if err != nil || len(findings) != 0 {
		t.Errorf("findings %v and error %v, want none", findings, err)
	}
}

func TestAnOperationWithoutAnOperationIDIsReported(t *testing.T) {
	document := strings.Replace(visibleDocument, `"operationId": "getOrder"`, `"summary": "Get one order"`, 1)
	findings, err := lint.Lint([]byte(document))
	if err != nil {
		t.Fatal(err)
	}
	want := lint.Finding{Rule: "operation-id", Pointer: "/paths/~1orders~1{orderId}/get", Message: "missing operationId"}
	if len(findings) != 1 || findings[0] != want {
		t.Errorf("findings %v, want only %v", findings, want)
	}
}

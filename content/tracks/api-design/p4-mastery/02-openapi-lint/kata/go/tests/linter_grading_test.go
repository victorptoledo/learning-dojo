package lint_test

import (
	"slices"
	"strings"
	"testing"

	"dojo/lint"
)

// clean follows the guide; every test breaks one thing.
const clean = `{
  "openapi": "3.2.0",
  "info": { "title": "Orders", "contact": { "name": "Orders team", "email": "orders-team@example.com" } },
  "security": [{ "bearer": ["orders:read"] }],
  "paths": {
    "/orders": {
      "get": {
        "operationId": "listOrders",
        "parameters": [{ "name": "cursor", "in": "query" }],
        "responses": {
          "200": { "description": "A page of orders" },
          "default": { "description": "An error", "content": { "application/problem+json": {} } }
        }
      },
      "post": {
        "operationId": "placeOrder",
        "requestBody": { "content": { "application/json": {} } },
        "responses": {
          "201": { "description": "Placed" },
          "422": { "description": "Rejected", "content": { "application/problem+json": {} } }
        }
      }
    },
    "/orders/{orderId}/line-items/{lineId}": {
      "parameters": [{ "name": "orderId", "in": "path", "required": true }],
      "get": {
        "operationId": "getLineItem",
        "parameters": [{ "name": "lineId", "in": "path", "required": true }],
        "responses": {
          "2XX": { "description": "The line item" },
          "404": { "description": "No such line item" }
        }
      }
    },
    "/health": {
      "get": {
        "operationId": "health",
        "security": [],
        "responses": { "204": { "description": "Healthy" } }
      }
    }
  },
  "components": {
    "schemas": {
      "Order": {
        "properties": {
          "id": { "type": "string" },
          "createdAt": { "type": "string" },
          "totalCents": { "type": "integer" }
        }
      }
    }
  }
}`

const noSecurity = "no security requirement: declare one, or security: [] for a public operation"

func wantFindings(t *testing.T, document string, want ...lint.Finding) {
	t.Helper()
	got, err := lint.Lint([]byte(document))
	if err != nil {
		t.Fatal(err)
	}
	if !slices.Equal(got, want) {
		t.Errorf("got %d findings, want %d", len(got), len(want))
		for _, finding := range got {
			t.Logf("got  %+v", finding)
		}
		for _, finding := range want {
			t.Logf("want %+v", finding)
		}
	}
}

// changed returns the clean document after one change.
func changed(t *testing.T, from, to string) string {
	t.Helper()
	if !strings.Contains(clean, from) {
		t.Fatalf("the document has no %s", from)
	}
	return strings.Replace(clean, from, to, 1)
}

func finding(rule, pointer, message string) lint.Finding {
	return lint.Finding{Rule: rule, Pointer: pointer, Message: message}
}

func TestADocumentThatFollowsTheGuideHasNoFindings(t *testing.T) {
	wantFindings(t, clean)
}

func TestADocumentThatIsNotJSONIsAnError(t *testing.T) {
	if _, err := lint.Lint([]byte("openapi: 3.2.0")); err == nil {
		t.Error("there is no error")
	}
}

func TestOpenAPIMustBe31Or32(t *testing.T) {
	wantFindings(t, changed(t, "3.2.0", "3.1.1"))
	wantFindings(t, changed(t, "3.2.0", "3.0.3"),
		finding("openapi-version", "/openapi", "openapi must be 3.1.x or 3.2.x, got 3.0.3"))
	wantFindings(t, changed(t, `"openapi": "3.2.0",`, ""),
		finding("openapi-version", "/openapi", "openapi must be 3.1.x or 3.2.x, got nothing"))
}

func TestTheOwnerMustBeReachable(t *testing.T) {
	want := finding("info-contact", "/info", "info.contact.email is required")
	wantFindings(t, changed(t, "orders-team@example.com", " "), want)
	wantFindings(t, changed(t, `"contact"`, `"team"`), want)
}

func TestPathsAreLowercaseKebabCaseWithoutATrailingSlash(t *testing.T) {
	wantFindings(t, changed(t, "line-items", "lineItems"), finding("path-kebab-case",
		"/paths/~1orders~1{orderId}~1lineItems~1{lineId}", "segment lineItems is not lowercase kebab-case"))
	wantFindings(t, changed(t, `"/health"`, `"/health/"`),
		finding("path-kebab-case", "/paths/~1health~1", "path ends with a slash"))
}

func TestPathsDoNotContainVerbs(t *testing.T) {
	wantFindings(t, changed(t, `"/orders"`, `"/get-orders"`), finding("path-no-verbs", "/paths/~1get-orders",
		"segment get-orders starts with the verb get: let the HTTP method say what happens"))
	wantFindings(t, changed(t, `"/orders"`, `"/addresses"`))
}

func TestEveryTemplateVariableIsADeclaredRequiredPathParameter(t *testing.T) {
	document := changed(t,
		`{ "name": "lineId", "in": "path", "required": true }`, `{ "name": "lineId", "in": "path" }`)
	wantFindings(t, document, finding("path-params-defined", "/paths/~1orders~1{orderId}~1line-items~1{lineId}/get",
		"path parameter lineId is not declared as a required path parameter"))
}

func TestOperationIDsExistAndAreUnique(t *testing.T) {
	wantFindings(t, changed(t, "placeOrder", "listOrders"),
		finding("operation-id", "/paths/~1orders/post", "duplicate operationId listOrders"))
	wantFindings(t, changed(t, `"operationId": "health"`, `"summary": "Health check"`),
		finding("operation-id", "/paths/~1health/get", "missing operationId"))
}

func TestEveryOperationHasASuccessResponse(t *testing.T) {
	wantFindings(t, changed(t, `"204"`, `"503"`),
		finding("success-response", "/paths/~1health/get/responses", "no 2xx response"))
}

func TestErrorResponsesWithABodyAreProblemDetails(t *testing.T) {
	document := changed(t, `"Rejected", "content": { "application/problem+json"`, `"Rejected", "content": { "application/json"`)
	wantFindings(t, document, finding("problem-json", "/paths/~1orders/post/responses/422",
		"error responses must use application/problem+json"))
}

func TestAGetHasNoRequestBody(t *testing.T) {
	document := changed(t, `"operationId": "health"`, `"operationId": "health", "requestBody": { "content": {} }`)
	wantFindings(t, document,
		finding("no-get-body", "/paths/~1health/get/requestBody", "a GET must not have a request body"))
}

func TestOperationsNeedSecurityUnlessTheySayTheyArePublic(t *testing.T) {
	for _, security := range []string{`"security": [],`, ""} {
		wantFindings(t, changed(t, `"security": [{ "bearer": ["orders:read"] }],`, security),
			finding("security-defined", "/paths/~1orders/get", noSecurity),
			finding("security-defined", "/paths/~1orders/post", noSecurity),
			finding("security-defined", "/paths/~1orders~1{orderId}~1line-items~1{lineId}/get", noSecurity))
	}
}

func TestSchemaPropertiesAreCamelCase(t *testing.T) {
	wantFindings(t, changed(t, "createdAt", "created~at"), finding("schema-camel-case",
		"/components/schemas/Order/properties/created~0at", "property created~at is not camelCase"))
}

func TestALegacyDocumentGetsEveryFindingSortedByPointerThenRule(t *testing.T) {
	const legacy = `{
	  "openapi": "3.0.3",
	  "info": { "title": "Legacy orders", "version": "1" },
	  "paths": {
	    "/getOrders": { "post": { "operationId": "listOrders", "responses": { "200": {} } } },
	    "/orders/{id}/": {
	      "get": {
	        "operationId": "listOrders",
	        "requestBody": { "content": { "application/json": {} } },
	        "responses": { "404": { "description": "missing", "content": { "application/json": {} } } }
	      }
	    },
	    "/order_items": {
	      "get": { "operationId": "listItems", "security": [], "responses": { "204": {} } }
	    }
	  },
	  "components": { "schemas": { "Order": { "properties": { "id": {}, "created_at": {}, "TotalCents": {} } } } }
	}`
	const order = "/paths/~1orders~1{id}~1"
	const schema = "/components/schemas/Order/properties"
	wantFindings(t, legacy,
		finding("schema-camel-case", schema+"/TotalCents", "property TotalCents is not camelCase"),
		finding("schema-camel-case", schema+"/created_at", "property created_at is not camelCase"),
		finding("info-contact", "/info", "info.contact.email is required"),
		finding("openapi-version", "/openapi", "openapi must be 3.1.x or 3.2.x, got 3.0.3"),
		finding("path-kebab-case", "/paths/~1getOrders", "segment getOrders is not lowercase kebab-case"),
		finding("path-no-verbs", "/paths/~1getOrders",
			"segment getOrders starts with the verb get: let the HTTP method say what happens"),
		finding("security-defined", "/paths/~1getOrders/post", noSecurity),
		finding("path-kebab-case", "/paths/~1order_items", "segment order_items is not lowercase kebab-case"),
		finding("path-kebab-case", order, "path ends with a slash"),
		finding("operation-id", order+"/get", "duplicate operationId listOrders"),
		finding("path-params-defined", order+"/get", "path parameter id is not declared as a required path parameter"),
		finding("security-defined", order+"/get", noSecurity),
		finding("no-get-body", order+"/get/requestBody", "a GET must not have a request body"),
		finding("success-response", order+"/get/responses", "no 2xx response"),
		finding("problem-json", order+"/get/responses/404", "error responses must use application/problem+json"))
}

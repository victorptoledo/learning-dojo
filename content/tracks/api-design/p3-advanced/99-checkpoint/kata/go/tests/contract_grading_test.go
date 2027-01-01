package exports_test

import (
	"encoding/json"
	"os"
	"slices"
	"strings"
	"testing"
)

// contract is openapi.json, which describes what the API does.
type contract struct {
	t    *testing.T
	root any
}

func readContract(t *testing.T) contract {
	t.Helper()
	text, err := os.ReadFile("openapi.json")
	if err != nil {
		t.Fatal(err)
	}
	c := contract{t: t}
	if err := json.Unmarshal(text, &c.root); err != nil {
		t.Fatalf("openapi.json: %v", err)
	}
	return c
}

// deref returns the node itself, or what its local $ref points at.
func (c contract) deref(node any) any {
	c.t.Helper()
	object, _ := node.(map[string]any)
	reference, ok := object["$ref"].(string)
	if !ok {
		return node
	}
	path := strings.Split(strings.TrimPrefix(reference, "#/"), "/")
	for i, token := range path {
		path[i] = strings.NewReplacer("~1", "/", "~0", "~").Replace(token)
	}
	return c.at(c.root, path...)
}

// at returns the node at this path, through references.
func (c contract) at(node any, path ...string) any {
	c.t.Helper()
	for _, key := range path {
		parent, _ := c.deref(node).(map[string]any)
		child, ok := parent[key]
		if !ok {
			c.t.Fatalf("%s is missing in %s", key, strings.Join(path, " > "))
		}
		node = child
	}
	return c.deref(node)
}

var operations = []struct{ path, method, scope string }{
	{"/exports", "post", "exports:write"},
	{"/exports/{exportId}", "get", "exports:read"},
}

func TestTheContractKeepsWhatWasReviewed(t *testing.T) {
	c := readContract(t)
	if version, _ := c.at(c.root, "openapi").(string); !strings.HasPrefix(version, "3.1") {
		t.Errorf("openapi: %q", version)
	}
	c.at(c.root, "paths", "/exports", "post", "responses", "202", "headers", "Location")
	c.at(c.root, "paths", "/exports/{exportId}", "get", "responses", "404")
	if scheme := c.at(c.root, "components", "securitySchemes", "partnerKey", "scheme"); scheme != "bearer" {
		t.Errorf("the scheme of partnerKey is %v", scheme)
	}
}

func TestEachOperationRequiresItsScope(t *testing.T) {
	c := readContract(t)
	for _, operation := range operations {
		security, _ := c.at(c.root, "paths", operation.path, operation.method, "security").([]any)
		if !slices.ContainsFunc(security, func(requirement any) bool {
			schemes, _ := requirement.(map[string]any)
			scopes, _ := schemes["partnerKey"].([]any)
			return slices.Contains(scopes, any(operation.scope))
		}) {
			t.Errorf("%s %s must require partnerKey with the scope %s", operation.method, operation.path, operation.scope)
		}
	}
}

func TestEachOperationDocuments401403And429AsProblems(t *testing.T) {
	c := readContract(t)
	for _, operation := range operations {
		responses := c.at(c.root, "paths", operation.path, operation.method, "responses")
		for _, code := range []string{"401", "403", "429"} {
			c.at(responses, code, "content", "application/problem+json")
		}
		for _, name := range []string{"Retry-After", "RateLimit", "RateLimit-Policy"} {
			c.at(responses, "429", "headers", name)
		}
	}
}

func TestThe202TellsClientsWhenToPoll(t *testing.T) {
	c := readContract(t)
	c.at(c.root, "paths", "/exports", "post", "responses", "202", "headers", "Retry-After")
}

func TestTheWebhookIsPartOfTheContract(t *testing.T) {
	c := readContract(t)
	webhook := c.at(c.root, "webhooks", "exportFinished", "post")
	parameters, _ := c.at(webhook, "parameters").([]any)
	for _, name := range []string{"webhook-id", "webhook-timestamp", "webhook-signature"} {
		if !slices.ContainsFunc(parameters, func(node any) bool {
			parameter, _ := c.deref(node).(map[string]any)
			declared, _ := parameter["name"].(string)
			return strings.EqualFold(declared, name) && parameter["in"] == "header" && parameter["required"] == true
		}) {
			t.Errorf("the webhook must declare the required header %s", name)
		}
	}
	c.at(webhook, "requestBody", "content", "application/json")
}

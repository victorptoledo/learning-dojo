using Xunit;

namespace Dojo.Tests;

public sealed class LinterGradingTest
{
    private const string NoSecurity = "no security requirement: declare one, or security: [] for a public operation";

    /// <summary>Follows the guide; every test breaks one thing.</summary>
    private const string Clean =
        """
        {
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
        }
        """;

    /// <summary>The findings of the clean document after one change.</summary>
    private static IReadOnlyList<Finding> Changed(string from, string to)
    {
        Assert.Contains(from, Clean);
        return Linter.Lint(Clean.Replace(from, to));
    }

    [Fact]
    public void ADocumentThatFollowsTheGuideHasNoFindings() => Assert.Empty(Linter.Lint(Clean));

    [Fact]
    public void OpenapiMustBe31Or32()
    {
        Assert.Empty(Changed("3.2.0", "3.1.1"));
        Assert.Equal(
            [new Finding("openapi-version", "/openapi", "openapi must be 3.1.x or 3.2.x, got 3.0.3")],
            Changed("3.2.0", "3.0.3"));
        Assert.Equal(
            [new Finding("openapi-version", "/openapi", "openapi must be 3.1.x or 3.2.x, got nothing")],
            Changed("\"openapi\": \"3.2.0\",", ""));
    }

    [Theory]
    [InlineData("orders-team@example.com", " ")]
    [InlineData("\"contact\"", "\"team\"")]
    public void TheOwnerMustBeReachable(string from, string to) =>
        Assert.Equal([new Finding("info-contact", "/info", "info.contact.email is required")], Changed(from, to));

    [Fact]
    public void PathsAreLowercaseKebabCaseWithoutATrailingSlash()
    {
        Assert.Equal(
            [
                new Finding(
                    "path-kebab-case", "/paths/~1orders~1{orderId}~1lineItems~1{lineId}",
                    "segment lineItems is not lowercase kebab-case"),
            ],
            Changed("line-items", "lineItems"));
        Assert.Equal(
            [new Finding("path-kebab-case", "/paths/~1health~1", "path ends with a slash")],
            Changed("\"/health\"", "\"/health/\""));
    }

    [Fact]
    public void PathsDoNotContainVerbs()
    {
        Assert.Equal(
            [
                new Finding(
                    "path-no-verbs", "/paths/~1get-orders",
                    "segment get-orders starts with the verb get: let the HTTP method say what happens"),
            ],
            Changed("\"/orders\"", "\"/get-orders\""));
        Assert.Empty(Changed("\"/orders\"", "\"/addresses\""));
    }

    [Fact]
    public void EveryTemplateVariableIsADeclaredRequiredPathParameter() => Assert.Equal(
        [
            new Finding(
                "path-params-defined", "/paths/~1orders~1{orderId}~1line-items~1{lineId}/get",
                "path parameter lineId is not declared as a required path parameter"),
        ],
        Changed(
            """{ "name": "lineId", "in": "path", "required": true }""", """{ "name": "lineId", "in": "path" }"""));

    [Fact]
    public void OperationIdsExistAndAreUnique()
    {
        Assert.Equal(
            [new Finding("operation-id", "/paths/~1orders/post", "duplicate operationId listOrders")],
            Changed("placeOrder", "listOrders"));
        Assert.Equal(
            [new Finding("operation-id", "/paths/~1health/get", "missing operationId")],
            Changed("\"operationId\": \"health\"", "\"summary\": \"Health check\""));
    }

    [Fact]
    public void EveryOperationHasASuccessResponse() => Assert.Equal(
        [new Finding("success-response", "/paths/~1health/get/responses", "no 2xx response")],
        Changed("\"204\"", "\"503\""));

    [Fact]
    public void ErrorResponsesWithABodyAreProblemDetails() => Assert.Equal(
        [
            new Finding(
                "problem-json", "/paths/~1orders/post/responses/422",
                "error responses must use application/problem+json"),
        ],
        Changed("\"Rejected\", \"content\": { \"application/problem+json\"", "\"Rejected\", \"content\": { \"application/json\""));

    [Fact]
    public void AGetHasNoRequestBody() => Assert.Equal(
        [new Finding("no-get-body", "/paths/~1health/get/requestBody", "a GET must not have a request body")],
        Changed("\"operationId\": \"health\"", "\"operationId\": \"health\", \"requestBody\": { \"content\": {} }"));

    [Theory]
    [InlineData("\"security\": [],")]
    [InlineData("")]
    public void OperationsNeedSecurityUnlessTheySayTheyArePublic(string security) => Assert.Equal(
        [
            new Finding("security-defined", "/paths/~1orders/get", NoSecurity),
            new Finding("security-defined", "/paths/~1orders/post", NoSecurity),
            new Finding("security-defined", "/paths/~1orders~1{orderId}~1line-items~1{lineId}/get", NoSecurity),
        ],
        Changed("""  "security": [{ "bearer": ["orders:read"] }],""", security));

    [Fact]
    public void SchemaPropertiesAreCamelCase() => Assert.Equal(
        [
            new Finding(
                "schema-camel-case", "/components/schemas/Order/properties/created~0at",
                "property created~at is not camelCase"),
        ],
        Changed("createdAt", "created~at"));

    [Fact]
    public void ALegacyDocumentGetsEveryFindingSortedByPointerThenRule()
    {
        const string Legacy =
            """
            {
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
            }
            """;
        const string Order = "/paths/~1orders~1{id}~1";
        const string Schema = "/components/schemas/Order/properties";
        Assert.Equal(
            [
                new Finding("schema-camel-case", $"{Schema}/TotalCents", "property TotalCents is not camelCase"),
                new Finding("schema-camel-case", $"{Schema}/created_at", "property created_at is not camelCase"),
                new Finding("info-contact", "/info", "info.contact.email is required"),
                new Finding("openapi-version", "/openapi", "openapi must be 3.1.x or 3.2.x, got 3.0.3"),
                new Finding(
                    "path-kebab-case", "/paths/~1getOrders", "segment getOrders is not lowercase kebab-case"),
                new Finding(
                    "path-no-verbs", "/paths/~1getOrders",
                    "segment getOrders starts with the verb get: let the HTTP method say what happens"),
                new Finding("security-defined", "/paths/~1getOrders/post", NoSecurity),
                new Finding(
                    "path-kebab-case", "/paths/~1order_items", "segment order_items is not lowercase kebab-case"),
                new Finding("path-kebab-case", Order, "path ends with a slash"),
                new Finding("operation-id", $"{Order}/get", "duplicate operationId listOrders"),
                new Finding(
                    "path-params-defined", $"{Order}/get",
                    "path parameter id is not declared as a required path parameter"),
                new Finding("security-defined", $"{Order}/get", NoSecurity),
                new Finding("no-get-body", $"{Order}/get/requestBody", "a GET must not have a request body"),
                new Finding("success-response", $"{Order}/get/responses", "no 2xx response"),
                new Finding(
                    "problem-json", $"{Order}/get/responses/404", "error responses must use application/problem+json"),
            ],
            Linter.Lint(Legacy));
    }
}

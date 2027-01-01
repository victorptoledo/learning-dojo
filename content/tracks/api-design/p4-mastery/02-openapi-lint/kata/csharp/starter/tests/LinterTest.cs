using Xunit;

namespace Dojo.Tests;

public sealed class LinterTest
{
    /// <summary>A document that follows the guide.</summary>
    private const string Clean =
        """
        {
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
        }
        """;

    [Fact]
    public void ADocumentThatFollowsTheGuideHasNoFindings() => Assert.Empty(Linter.Lint(Clean));

    [Fact]
    public void AnOperationWithoutAnOperationIdIsReported() => Assert.Equal(
        [new Finding("operation-id", "/paths/~1orders~1{orderId}/get", "missing operationId")],
        Linter.Lint(Clean.Replace("\"operationId\": \"getOrder\"", "\"summary\": \"Get one order\"")));
}

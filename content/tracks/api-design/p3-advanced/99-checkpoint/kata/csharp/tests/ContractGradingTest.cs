using System.Text.Json.Nodes;
using Xunit;

namespace Dojo.Tests;

/// <summary>The OpenAPI contract describes what the API does.</summary>
public sealed class ContractGradingTest
{
    private readonly JsonNode root = JsonNode.Parse(File.ReadAllText(Path.Combine(
        Environment.GetEnvironmentVariable("DOJO_KATA_DIR") ?? Path.Combine(AppContext.BaseDirectory, "../../.."),
        "openapi.json")))!;

    /// <summary>The node at this path, through local references.</summary>
    private JsonNode At(JsonNode node, params string[] path)
    {
        foreach (var key in path)
        {
            Assert.True(Deref(node) is JsonObject parent && parent[key] is not null, $"{key} is missing in {string.Join(" > ", path)}");
            node = Deref(node)[key]!;
        }

        return Deref(node);
    }

    private JsonNode Deref(JsonNode node) => node is JsonObject && (string?)node["$ref"] is { } reference
        ? At(root, [.. reference[2..].Split('/').Select(token => token.Replace("~1", "/").Replace("~0", "~"))])
        : node;

    [Fact]
    public void TheContractKeepsWhatWasReviewed()
    {
        Assert.StartsWith("3.1", (string?)root["openapi"]);
        At(root, "paths", "/exports", "post", "responses", "202", "headers", "Location");
        At(root, "paths", "/exports/{exportId}", "get", "responses", "404");
        Assert.Equal("bearer", (string?)At(root, "components", "securitySchemes", "partnerKey", "scheme"));
    }

    [Theory]
    [InlineData("/exports", "post", "exports:write")]
    [InlineData("/exports/{exportId}", "get", "exports:read")]
    public void EachOperationRequiresItsScope(string path, string method, string scope)
    {
        var security = At(root, "paths", path, method, "security").AsArray();
        Assert.Contains(security, requirement =>
            requirement?["partnerKey"] is JsonArray scopes && scopes.Any(declared => (string?)declared == scope));
    }

    [Theory]
    [InlineData("/exports", "post")]
    [InlineData("/exports/{exportId}", "get")]
    public void EachOperationDocuments401403And429AsProblems(string path, string method)
    {
        var responses = At(root, "paths", path, method, "responses");
        foreach (var code in (string[])["401", "403", "429"])
        {
            At(responses, code, "content", "application/problem+json");
        }

        foreach (var name in (string[])["Retry-After", "RateLimit", "RateLimit-Policy"])
        {
            At(responses, "429", "headers", name);
        }
    }

    [Fact]
    public void The202TellsClientsWhenToPoll() =>
        At(root, "paths", "/exports", "post", "responses", "202", "headers", "Retry-After");

    [Fact]
    public void TheWebhookIsPartOfTheContract()
    {
        var webhook = At(root, "webhooks", "exportFinished", "post");
        var required = At(webhook, "parameters").AsArray()
            .Select(parameter => Deref(parameter!))
            .Where(parameter => (string?)parameter["in"] == "header" && (bool?)parameter["required"] == true)
            .Select(parameter => ((string?)parameter["name"])?.ToLowerInvariant())
            .ToHashSet();
        Assert.Superset(new HashSet<string?> { "webhook-id", "webhook-timestamp", "webhook-signature" }, required);
        At(webhook, "requestBody", "content", "application/json");
    }
}

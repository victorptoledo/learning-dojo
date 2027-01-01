using System.Text.Json.Nodes;
using System.Text.Json;
using System.Text.RegularExpressions;

namespace Dojo;

/// <summary>Checks an OpenAPI document against the company's API style guide (see README.md).</summary>
public static partial class Linter
{
    private const string ProblemJson = "application/problem+json";

    private static readonly string[] Methods = ["get", "put", "post", "delete", "options", "head", "patch", "trace"];

    private static readonly HashSet<string> Verbs =
        ["get", "list", "fetch", "create", "add", "update", "delete", "remove"];

    /// <summary>Every finding in the document, sorted by pointer, then rule, then message.</summary>
    public static IReadOnlyList<Finding> Lint(string json)
    {
        var document = JsonSerializer.Deserialize<OpenApi>(json, JsonSerializerOptions.Web)
            ?? throw new JsonException("the document is null");
        return
        [
            .. CheckRoot(document)
                .Concat((document.Paths ?? []).SelectMany(path => CheckPath(path.Key)))
                .Concat(CheckOperations(document))
                .Concat(CheckSchemas(document))
                .OrderBy(finding => finding.Pointer, StringComparer.Ordinal)
                .ThenBy(finding => finding.Rule, StringComparer.Ordinal)
                .ThenBy(finding => finding.Message, StringComparer.Ordinal),
        ];
    }

    private static IEnumerable<Finding> CheckRoot(OpenApi document)
    {
        if (!Version().IsMatch(document.Openapi ?? ""))
        {
            yield return new Finding(
                "openapi-version", "/openapi", $"openapi must be 3.1.x or 3.2.x, got {document.Openapi ?? "nothing"}");
        }

        if (string.IsNullOrWhiteSpace(document.Info?.Contact?.Email))
        {
            yield return new Finding("info-contact", "/info", "info.contact.email is required");
        }
    }

    private static IEnumerable<Finding> CheckPath(string path)
    {
        var pointer = $"/paths/{Escape(path)}";
        if (path != "/" && path.EndsWith('/'))
        {
            yield return new Finding("path-kebab-case", pointer, "path ends with a slash");
        }

        foreach (var segment in path.Split('/').Where(part => part != "" && !part.StartsWith('{')))
        {
            if (!KebabCase().IsMatch(segment))
            {
                yield return new Finding("path-kebab-case", pointer, $"segment {segment} is not lowercase kebab-case");
            }

            var word = FirstWord().Match(segment).Value;
            if (Verbs.Contains(word))
            {
                yield return new Finding(
                    "path-no-verbs", pointer,
                    $"segment {segment} starts with the verb {word}: let the HTTP method say what happens");
            }
        }
    }

    private static IEnumerable<Finding> CheckOperations(OpenApi document)
    {
        var operationIds = new HashSet<string>();
        foreach (var (path, node) in document.Paths ?? [])
        {
            var item = node?.AsObject() ?? [];
            var shared = Read<List<Parameter>>(item["parameters"]) ?? [];
            foreach (var method in Methods.Where(item.ContainsKey))
            {
                var operation = Read<Operation>(item[method]) ?? new Operation();
                var pointer = $"/paths/{Escape(path)}/{method}";
                var findings = CheckParameters(path, pointer, [.. shared, .. operation.Parameters ?? []])
                    .Concat(CheckOperation(document, method, pointer, operation, operationIds));
                foreach (var finding in findings)
                {
                    yield return finding;
                }
            }
        }
    }

    private static IEnumerable<Finding> CheckParameters(string path, string pointer, List<Parameter> parameters) =>
        from template in Template().Matches(path)
        let name = template.Groups[1].Value
        where !parameters.Contains(new Parameter(name, "path", true))
        select new Finding(
            "path-params-defined", pointer, $"path parameter {name} is not declared as a required path parameter");

    private static IEnumerable<Finding> CheckOperation(
        OpenApi document, string method, string pointer, Operation operation, HashSet<string> operationIds)
    {
        if (operation.OperationId is null)
        {
            yield return new Finding("operation-id", pointer, "missing operationId");
        }
        else if (!operationIds.Add(operation.OperationId))
        {
            yield return new Finding("operation-id", pointer, $"duplicate operationId {operation.OperationId}");
        }

        if (method == "get" && operation.RequestBody is not null)
        {
            yield return new Finding("no-get-body", $"{pointer}/requestBody", "a GET must not have a request body");
        }

        if (operation.Security is null && document.Security is null or { Count: 0 })
        {
            yield return new Finding(
                "security-defined", pointer,
                "no security requirement: declare one, or security: [] for a public operation");
        }

        var responses = operation.Responses ?? [];
        if (!responses.Keys.Any(Success().IsMatch))
        {
            yield return new Finding("success-response", $"{pointer}/responses", "no 2xx response");
        }

        foreach (var (code, response) in responses)
        {
            if (code is ['4' or '5', ..] or "default"
                && response.Content is { Count: > 0 } content
                && !content.ContainsKey(ProblemJson))
            {
                yield return new Finding(
                    "problem-json", $"{pointer}/responses/{Escape(code)}", $"error responses must use {ProblemJson}");
            }
        }
    }

    private static IEnumerable<Finding> CheckSchemas(OpenApi document) =>
        from schema in document.Components?.Schemas ?? []
        from property in schema.Value.Properties ?? []
        where !CamelCase().IsMatch(property.Key)
        select new Finding(
            "schema-camel-case",
            $"/components/schemas/{Escape(schema.Key)}/properties/{Escape(property.Key)}",
            $"property {property.Key} is not camelCase");

    /// <summary>RFC 6901: "~" becomes "~0" and "/" becomes "~1".</summary>
    private static string Escape(string token) => token.Replace("~", "~0").Replace("/", "~1");

    private static T? Read<T>(JsonNode? node) => node.Deserialize<T>(JsonSerializerOptions.Web);

    [GeneratedRegex(@"^3\.[12]\.\d+$")]
    private static partial Regex Version();

    [GeneratedRegex("^[a-z0-9]+(-[a-z0-9]+)*$")]
    private static partial Regex KebabCase();

    [GeneratedRegex("^[a-z]+")]
    private static partial Regex FirstWord();

    [GeneratedRegex("^[a-z][a-zA-Z0-9]*$")]
    private static partial Regex CamelCase();

    [GeneratedRegex(@"\{([^}]+)\}")]
    private static partial Regex Template();

    [GeneratedRegex(@"^2(\d\d|XX)$")]
    private static partial Regex Success();
}

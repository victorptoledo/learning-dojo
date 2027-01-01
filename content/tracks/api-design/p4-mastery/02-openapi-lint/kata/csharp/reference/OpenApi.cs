using System.Text.Json.Nodes;

namespace Dojo;

/// <summary>The parts of an OpenAPI document that the rules read. Anything can be missing.</summary>
public sealed record OpenApi(
    string? Openapi, Info? Info, IReadOnlyList<JsonNode>? Security, JsonObject? Paths, Components? Components);

public sealed record Info(Contact? Contact);

public sealed record Contact(string? Email);

public sealed record Components(Dictionary<string, Schema>? Schemas);

public sealed record Schema(Dictionary<string, JsonNode?>? Properties);

public sealed record Parameter(string? Name, string? In, bool Required = false);

public sealed record Operation(
    string? OperationId = null,
    IReadOnlyList<Parameter>? Parameters = null,
    JsonNode? RequestBody = null,
    IReadOnlyList<JsonNode>? Security = null,
    Dictionary<string, Response>? Responses = null);

public sealed record Response(Dictionary<string, JsonNode?>? Content);

namespace Dojo;

/// <summary>One violation of the style guide.</summary>
/// <param name="Rule">the rule id, for example "operation-id"</param>
/// <param name="Pointer">where it is, as an RFC 6901 JSON Pointer, for example "/paths/~1orders/get"</param>
/// <param name="Message">what is wrong, for a human</param>
public sealed record Finding(string Rule, string Pointer, string Message);

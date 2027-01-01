namespace Dojo;

/// <summary>Checks an OpenAPI document against the company's API style guide (see README.md).</summary>
public static class Linter
{
    /// <summary>Every finding in the document, sorted by pointer, then rule, then message.</summary>
    public static IReadOnlyList<Finding> Lint(string json)
    {
        throw new NotImplementedException("todo");
    }
}

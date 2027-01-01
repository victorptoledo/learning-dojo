using Xunit;

namespace Dojo.Tests;

public sealed class PiiRedactorGradingTest
{
    private static readonly Dictionary<string, PiiKind> Classes = new()
    {
        ["email"] = PiiKind.Email,
        ["phone"] = PiiKind.Phone,
        ["name"] = PiiKind.Name,
        ["taxId"] = PiiKind.Secret,
    };

    private readonly OrderedDictionary<string, object?> record = new()
    {
        ["id"] = 42,
        ["name"] = "Ana Souza",
        ["email"] = "ana.souza@example.com",
        ["phone"] = "+55 (11) 98765-4321",
        ["taxId"] = "123.456.789-09",
        ["plan"] = "pro",
    };

    private static List<KeyValuePair<string, object?>> Redact(
        OrderedDictionary<string, object?> record, params string[] scopes) =>
        [.. PiiRedactor.Redact(record, Classes, scopes.ToHashSet())];

    [Fact]
    public void WithoutTheScopeFieldsAreMaskedAndSecretsRemoved() => Assert.Equal(
        [
            new("id", 42),
            new("name", "A."),
            new("email", "a***@example.com"),
            new("phone", "***4321"),
            new("plan", "pro"),
        ],
        Redact(record, "orders:read"));

    [Fact]
    public void WithPiiReadEverythingIsReturnedInANewDictionary()
    {
        Assert.Equal([.. record], Redact(record, "pii:read"));
        Assert.NotSame(record, PiiRedactor.Redact(record, Classes, new HashSet<string> { "pii:read" }));
    }

    [Fact]
    public void TheInputIsNeverChangedAndNullStaysNull()
    {
        record["email"] = null;
        List<KeyValuePair<string, object?>> copy = [.. record];
        Assert.Contains(new("email", null), Redact(record));
        Assert.Equal(copy, [.. record]);
    }

    [Fact]
    public void OddValuesAreFullyMasked() => Assert.Equal(
        [new("email", "***"), new("phone", "***")],
        Redact(new() { ["email"] = "not-an-email", ["phone"] = "12" }));
}

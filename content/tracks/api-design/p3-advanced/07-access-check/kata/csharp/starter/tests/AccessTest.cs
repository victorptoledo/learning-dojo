using Xunit;

namespace Dojo.Tests;

public sealed class AccessTest
{
    [Fact]
    public void AnEditorCanRead()
    {
        var rbac = new Rbac(
            new Dictionary<string, IReadOnlySet<string>>
            {
                ["viewer"] = new HashSet<string> { "documents:read" },
                ["editor"] = new HashSet<string> { "documents:write" },
            },
            new Dictionary<string, IReadOnlySet<string>> { ["editor"] = new HashSet<string> { "viewer" } });
        Assert.True(rbac.Allows(["editor"], "documents:read"));
    }

    [Fact]
    public void AnEmailIsMaskedWithoutTheScope()
    {
        var redacted = PiiRedactor.Redact(
            new() { ["email"] = "ana@example.com" },
            new Dictionary<string, PiiKind> { ["email"] = PiiKind.Email },
            new HashSet<string>());
        Assert.Equal("a***@example.com", redacted["email"]);
    }
}

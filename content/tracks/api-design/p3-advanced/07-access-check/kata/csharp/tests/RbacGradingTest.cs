using Xunit;

namespace Dojo.Tests;

public sealed class RbacGradingTest
{
    private readonly Rbac rbac = new(
        Roles(
            ("viewer", ["documents:read"]),
            ("editor", ["documents:write"]),
            ("admin", ["users:manage", "documents:*"]),
            ("auditor", ["audit:read"])),
        Roles(("editor", ["viewer"]), ("admin", ["editor"])));

    private static Dictionary<string, IReadOnlySet<string>> Roles(params (string Role, string[] Values)[] entries) =>
        entries.ToDictionary(entry => entry.Role, entry => (IReadOnlySet<string>)entry.Values.ToHashSet());

    [Fact]
    public void RolesInheritTransitively()
    {
        Assert.True(rbac.Allows(["editor"], "documents:read"));
        Assert.True(rbac.Allows(["admin"], "documents:read"));
        Assert.False(rbac.Allows(["viewer"], "documents:write"));
    }

    [Fact]
    public void AWildcardGrantsEveryActionOnItsTypeOnly()
    {
        Assert.True(rbac.Allows(["admin"], "documents:delete"));
        Assert.False(rbac.Allows(["admin"], "audit:read"));
        Assert.False(rbac.Allows(["admin"], "documentsx:read"));
    }

    [Fact]
    public void AnyOfSeveralRolesIsEnoughAndUnknownRolesGrantNothing()
    {
        Assert.True(rbac.Allows(["viewer", "auditor"], "audit:read"));
        Assert.False(rbac.Allows(["intern"], "documents:read"));
        Assert.False(rbac.Allows([], "documents:read"));
    }

    [Fact]
    public void AnInheritanceCycleIsRefused() => Assert.ThrowsAny<ArgumentException>(
        () => new Rbac(Roles(("a", ["x:read"])), Roles(("a", ["b"]), ("b", ["c"]), ("c", ["a"]))));

    [Fact]
    public void ARoleReachedByTwoPathsIsNotACycle()
    {
        var diamond = new Rbac(
            Roles(("base", ["x:read"])), Roles(("top", ["left", "right"]), ("left", ["base"]), ("right", ["base"])));
        Assert.True(diamond.Allows(["top"], "x:read"));
    }
}

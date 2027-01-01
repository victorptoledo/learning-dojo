using Xunit;

namespace Dojo.Tests;

public sealed class RelationGraphGradingTest
{
    private readonly RelationGraph graph = new();

    [Fact]
    public void OwnersAreEditorsAndEditorsAreViewersButNotTheReverse()
    {
        graph.Write("document:roadmap", "owner", "user:ana");
        graph.Write("document:roadmap", "viewer", "user:carl");
        Assert.True(graph.Check("document:roadmap", "owner", "user:ana"));
        Assert.True(graph.Check("document:roadmap", "editor", "user:ana"));
        Assert.True(graph.Check("document:roadmap", "viewer", "user:ana"));
        Assert.False(graph.Check("document:roadmap", "editor", "user:carl"));
        Assert.False(graph.Check("document:roadmap", "viewer", "user:zoe"));
    }

    [Fact]
    public void GroupMembersGetWhatTheGroupGets()
    {
        graph.Write("group:eng", "member", "user:bob");
        graph.Write("document:spec", "editor", "group:eng#member");
        Assert.True(graph.Check("document:spec", "editor", "user:bob"));
        Assert.True(graph.Check("document:spec", "viewer", "user:bob"));
        Assert.False(graph.Check("document:spec", "owner", "user:bob"));
    }

    [Fact]
    public void ViewersOfAParentFolderViewItsDocumentsThroughNestedFolders()
    {
        graph.Write("group:eng", "member", "user:bob");
        graph.Write("folder:company", "viewer", "group:eng#member");
        graph.Write("folder:plans", "parent", "folder:company");
        graph.Write("document:roadmap", "parent", "folder:plans");
        Assert.True(graph.Check("document:roadmap", "viewer", "user:bob"));
        Assert.False(graph.Check("document:roadmap", "editor", "user:bob"), "parents pass on viewing only");
    }

    [Fact]
    public void CyclesInTheDataTerminate()
    {
        graph.Write("folder:a", "parent", "folder:b");
        graph.Write("folder:b", "parent", "folder:a");
        graph.Write("group:x", "member", "group:y#member");
        graph.Write("group:y", "member", "group:x#member");
        Assert.False(graph.Check("folder:a", "viewer", "user:ana"));
        Assert.False(graph.Check("group:x", "member", "user:ana"));
        graph.Write("folder:b", "viewer", "user:ana");
        Assert.True(graph.Check("folder:a", "viewer", "user:ana"));
    }

    [Fact]
    public void DeletingATupleRevokesAccess()
    {
        graph.Write("group:eng", "member", "user:bob");
        graph.Write("document:spec", "viewer", "group:eng#member");
        graph.Delete("group:eng", "member", "user:bob");
        graph.Delete("group:other", "member", "user:bob");
        Assert.False(graph.Check("document:spec", "viewer", "user:bob"));
    }
}

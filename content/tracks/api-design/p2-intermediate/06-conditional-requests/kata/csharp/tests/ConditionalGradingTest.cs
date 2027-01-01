using Xunit;

namespace Dojo.Tests;

public sealed class ConditionalGradingTest : IDisposable
{
    private const string Readme = "/documents/readme";
    private const string Seeded = "Wed, 01 Apr 2026 12:00:00 GMT";

    private readonly TestApi api = new(builder => DocumentsApi.Build(builder, new DocumentStore()));

    public void Dispose() => api.Dispose();

    private Task<Answer> Get(string path, params (string Name, string Value)[] headers) =>
        api.Send("GET", path, null, headers);

    private Task<Answer> Delete(string path, params (string Name, string Value)[] headers) =>
        api.Send("DELETE", path, null, headers);

    private Task<Answer> Replace(string path, string? ifMatch, string title = "Changed") => api.Send(
        "PUT", path, $$"""{"title": "{{title}}", "body": "edited"}""", ifMatch is null ? [] : [("If-Match", ifMatch)]);

    /// <summary>The path and the ETag of a new document.</summary>
    private async Task<(string Path, string ETag)> Create()
    {
        var answer = await api.Send("POST", "/documents", """{"title": "Plan", "body": "first draft"}""");
        Assert.Equal(201, answer.Status);
        Assert.NotEqual("", answer.Header("ETag"));
        return (answer.Header("Location"), answer.Header("ETag"));
    }

    private static string? Title(Answer answer) => (string?)answer.Json["title"];

    private static void AssertProblem(Answer answer, int status, string type)
    {
        Assert.Equal(status, answer.Status);
        Assert.StartsWith("application/problem+json", answer.Header("Content-Type"));
        Assert.Equal($"https://api.dojo.example/problems/{type}", (string?)answer.Json["type"]);
    }

    [Fact]
    public async Task AReadCarriesAStrongETagLastModifiedAndARevalidatePolicy()
    {
        var answer = await Get(Readme);
        Assert.Equal(200, answer.Status);
        Assert.Matches("^\"[^\"]+\"$", answer.Header("ETag"));
        Assert.Equal(Seeded, answer.Header("Last-Modified"));
        Assert.Contains("no-cache", answer.Header("Cache-Control"));
        Assert.Equal("README", Title(answer));
    }

    [Fact]
    public async Task IfNoneMatchWithTheCurrentETagIsA304WithoutABody()
    {
        var first = await Get(Readme);
        var again = await Get(Readme, ("If-None-Match", first.Header("ETag")));
        Assert.Equal((304, ""), (again.Status, again.Text));
        foreach (var name in new[] { "ETag", "Last-Modified", "Cache-Control" })
        {
            Assert.Equal(first.Header(name), again.Header(name));
        }
    }

    [Fact]
    public async Task IfNoneMatchTakesListsWeakTagsAndAStar()
    {
        var etag = (await Get(Readme)).Header("ETag");
        foreach (var tags in new[] { $"\"nope\", {etag}", $"W/{etag}", "*" })
        {
            Assert.Equal((tags, 304), (tags, (await Get(Readme, ("If-None-Match", tags))).Status));
        }

        var other = await Get(Readme, ("If-None-Match", "\"nope\""));
        Assert.Equal((200, "README"), (other.Status, Title(other)));
    }

    [Fact]
    public async Task IfModifiedSinceWorksWhenThereIsNoIfNoneMatch()
    {
        Assert.Equal(304, (await Get(Readme, ("If-Modified-Since", Seeded))).Status);
        Assert.Equal(200, (await Get(Readme, ("If-Modified-Since", "Tue, 31 Mar 2026 12:00:00 GMT"))).Status);
        Assert.Equal(200, (await Get(Readme, ("If-Modified-Since", Seeded), ("If-None-Match", "\"nope\""))).Status);
    }

    [Fact]
    public async Task AChangeWithoutIfMatchIsA428AndChangesNothing()
    {
        var (path, _) = await Create();
        AssertProblem(await Replace(path, null), 428, "precondition-required");
        Assert.Equal("Plan", Title(await Get(path)));
    }

    [Fact]
    public async Task AChangeWithTheCurrentETagSucceedsAndGetsANewETag()
    {
        var (path, etag) = await Create();
        var changed = await Replace(path, etag, "Plan v2");
        Assert.Equal((200, "Plan v2"), (changed.Status, Title(changed)));
        Assert.NotEqual(etag, changed.Header("ETag"));
        var again = await Get(path, ("If-None-Match", etag));
        Assert.Equal((200, changed.Header("ETag")), (again.Status, again.Header("ETag")));
    }

    [Fact]
    public async Task TheSecondOfTwoEditorsGetsA412InsteadOfALostUpdate()
    {
        var (path, _) = await Create();
        var readByAlice = (await Get(path)).Header("ETag");
        var readByBob = (await Get(path)).Header("ETag");
        Assert.Equal(200, (await Replace(path, readByAlice, "Alice's edit")).Status);
        AssertProblem(await Replace(path, readByBob, "Bob's edit"), 412, "precondition-failed");
        Assert.Equal("Alice's edit", Title(await Get(path)));
    }

    [Fact]
    public async Task IfMatchComparesStronglyAndAcceptsAListAndAStar()
    {
        var (path, etag) = await Create();
        AssertProblem(await Replace(path, $"W/{etag}"), 412, "precondition-failed");
        Assert.Equal(200, (await Replace(path, $"\"other\", {etag}")).Status);
        Assert.Equal(200, (await Replace(path, "*")).Status);
    }

    [Fact]
    public async Task DeleteNeedsTheCurrentETagToo()
    {
        var (path, etag) = await Create();
        AssertProblem(await Delete(path), 428, "precondition-required");
        var current = (await Replace(path, etag)).Header("ETag");
        AssertProblem(await Delete(path, ("If-Match", etag)), 412, "precondition-failed");
        Assert.Equal(204, (await Delete(path, ("If-Match", current))).Status);
        AssertProblem(await Get(path), 404, "document-not-found");
    }
}

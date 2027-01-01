using System.Text.Json;
using System.Text;
using Xunit;

namespace Dojo.Tests;

public sealed class TrackerGradingTest : IDisposable
{
    private const string Issue = "/projects/DOJO/issues/1";

    private readonly TestApi api = new(builder => TrackerApi.Build(builder, new Tracker()));

    public void Dispose() => api.Dispose();

    private Task<Answer> Get(string path) => api.Send("GET", path);

    private Task<Answer> AddProject(string key = "DOJO", string name = "A project") =>
        api.Send("POST", "/projects", JsonSerializer.Serialize(new { key, name }));

    private Task<Answer> AddIssue(string title = "fix it", string? assignee = null, string key = "DOJO") =>
        api.Send("POST", $"/projects/{key}/issues", JsonSerializer.Serialize(new { title, assignee }));

    private async Task<(int Status, string ETag, string Text)> Patch(string path, string? ifMatch, string json)
    {
        using var request = new HttpRequestMessage(HttpMethod.Patch, path)
        {
            Content = new StringContent(json, Encoding.UTF8, "application/merge-patch+json"),
        };
        if (ifMatch is not null)
        {
            request.Headers.TryAddWithoutValidation("If-Match", ifMatch);
        }

        using var response = await api.Client.SendAsync(request);
        var text = await response.Content.ReadAsStringAsync();
        return ((int)response.StatusCode, response.Headers.ETag?.Tag ?? "", text);
    }

    private static string? Text(Answer answer, string field) => answer.Json[field]?.ToString();

    [Fact]
    public async Task IssuesAreNumberedPerProject()
    {
        await AddProject();
        await AddProject("BETA");
        var first = await AddIssue();
        Assert.Equal((201, "DOJO-1"), (first.Status, Text(first, "key")));
        Assert.EndsWith("/projects/DOJO/issues/1", first.Header("Location"));
        Assert.Equal("2", Text(await AddIssue(), "number"));
        Assert.Equal("BETA-1", Text(await AddIssue(key: "BETA"), "key"));
    }

    [Fact]
    public async Task ProjectsAndIssuesAreValidated()
    {
        Assert.Equal(201, (await AddProject()).Status);
        Assert.Equal(400, (await AddProject("lower")).Status);
        Assert.Equal(400, (await AddProject("OK", " ")).Status);
        Assert.Equal(409, (await AddProject()).Status);
        Assert.Equal(400, (await AddIssue(" ")).Status);
        Assert.Equal(400, (await AddIssue(new string('x', 201))).Status);
        Assert.Equal(404, (await AddIssue(key: "NOPE")).Status);
    }

    [Fact]
    public async Task AnIssueHasItsVersionAsETag()
    {
        await AddProject();
        Assert.Equal("\"0\"", (await AddIssue()).Header("ETag"));
        var read = await Get(Issue);
        Assert.Equal((200, "\"0\"", "OPEN"), (read.Status, read.Header("ETag"), Text(read, "status")));
        var missing = await Get("/projects/DOJO/issues/9");
        Assert.Equal((404, "issue DOJO-9 not found"), (missing.Status, Text(missing, "detail")));
        Assert.Equal(404, (await Get("/projects/DOJO/issues/0")).Status);
    }

    [Fact]
    public async Task PatchNeedsIfMatchAndRefusesStaleVersions()
    {
        await AddProject();
        await AddIssue();
        Assert.Equal(428, (await Patch(Issue, null, """{"status": "DONE"}""")).Status);
        var changed = await Patch(Issue, "\"0\"", """{"status": "IN_PROGRESS"}""");
        Assert.Equal((200, "\"1\""), (changed.Status, changed.ETag));
        Assert.Contains("IN_PROGRESS", changed.Text);
        var stale = await Patch(Issue, "\"0\"", """{"status": "DONE"}""");
        Assert.Equal(412, stale.Status);
        Assert.Contains("the issue changed; its version is now 1", stale.Text);
        Assert.Equal(412, (await Patch(Issue, "\"one\"", """{"status": "DONE"}""")).Status);
        Assert.Equal("IN_PROGRESS", Text(await Get(Issue), "status"));
    }

    [Fact]
    public async Task AMergePatchSetsPresentFieldsAndNullClears()
    {
        await AddProject();
        await AddIssue("patch me", "ada");
        await Patch(Issue, "\"0\"", """{"title": "patched"}""");
        var patched = await Get(Issue);
        Assert.Equal(
            ("patched", "ada", "OPEN"), (Text(patched, "title"), Text(patched, "assignee"), Text(patched, "status")));
        Assert.Equal(200, (await Patch(Issue, "\"1\"", """{"assignee": null}""")).Status);
        var cleared = await Get(Issue);
        Assert.Equal(("patched", null), (Text(cleared, "title"), Text(cleared, "assignee")));
    }

    [Theory]
    [InlineData("""{"status": "LATER"}""")]
    [InlineData("""{"number": 7}""")]
    [InlineData("""{"title": ""}""")]
    [InlineData("""{"title": null}""")]
    [InlineData("""{"title": "kept out", "version": 3}""")]
    [InlineData("""["title"]""")]
    public async Task BadPatchesAre400AndChangeNothing(string patch)
    {
        await AddProject();
        await AddIssue();
        Assert.Equal(400, (await Patch(Issue, "\"0\"", patch)).Status);
        var read = await Get(Issue);
        Assert.Equal(("\"0\"", "fix it"), (read.Header("ETag"), Text(read, "title")));
    }

    [Fact]
    public async Task ListsAreFilteredPaginatedAndSortedByNumber()
    {
        await AddProject();
        foreach (var assignee in new[] { "ada", "linus", "ada", "ada" })
        {
            await AddIssue("t", assignee);
        }

        await Patch("/projects/DOJO/issues/4", "\"0\"", """{"status": "DONE"}""");
        var found = await Get("/projects/DOJO/issues?assignee=ada&status=OPEN");
        Assert.Equal("2", Text(found, "total"));
        Assert.Equal(["DOJO-1", "DOJO-3"], found.Json["items"]!.AsArray().Select(issue => (string?)issue?["key"]));
        var second = await Get("/projects/DOJO/issues?page=1&size=3");
        Assert.Equal([4], second.Json["items"]!.AsArray().Select(issue => (int?)issue?["number"]));
        Assert.Equal(("1", "3", "4"), (Text(second, "page"), Text(second, "size"), Text(second, "total")));
    }

    [Fact]
    public async Task OutOfRangePagesAndUnknownFiltersAre400()
    {
        await AddProject();
        foreach (var query in new[] { "size=51", "size=0", "page=-1", "page=x", "status=SOMEDAY" })
        {
            Assert.Equal((query, 400), (query, (await Get($"/projects/DOJO/issues?{query}")).Status));
        }

        Assert.Equal(404, (await Get("/projects/NOPE/issues")).Status);
    }

    [Fact]
    public async Task ConcurrentRequestsGetDifferentNumbersAndOnePatchWins()
    {
        await AddProject();
        var created = await Task.WhenAll(Enumerable.Range(0, 200).Select(_ => Task.Run(() => AddIssue())));
        Assert.Equal(
            Enumerable.Range(1, 200), created.Select(answer => (int?)answer.Json["number"] ?? 0).Order());
        var answers = await Task.WhenAll(Enumerable.Range(0, 8).Select(i =>
            Task.Run(() => Patch(Issue, "\"0\"", $$"""{"title": "edit {{i}}"}"""))));
        Assert.Equal([200, 412, 412, 412, 412, 412, 412, 412], answers.Select(answer => answer.Status).Order());
    }
}

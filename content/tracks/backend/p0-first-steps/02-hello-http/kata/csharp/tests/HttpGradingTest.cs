using System.Text;
using Xunit;

namespace Dojo.Tests;

/// <summary>Every test starts from the two original articles.</summary>
public sealed class HttpGradingTest : IDisposable
{
    private readonly TestApi api = new(builder => ArticlesApi.Build(builder, new ArticleStore()));

    public void Dispose() => api.Dispose();

    private Task<Answer> Get(string path, params (string Name, string Value)[] headers) =>
        api.Send("GET", path, null, headers);

    private Task<Answer> Put(int id, string title, params (string Name, string Value)[] headers) =>
        api.Send("PUT", $"/articles/{id}", $$"""{"title": "{{title}}", "body": "text"}""", headers);

    private static string? Title(Answer answer) => (string?)answer.Json["title"];

    [Fact]
    public async Task GetAnswersJsonWithAnETagAndCacheControl()
    {
        var answer = await Get("/articles/1");
        Assert.Equal(200, answer.Status);
        Assert.StartsWith("application/json", answer.Header("Content-Type"));
        Assert.Equal("\"v1\"", answer.Header("ETag"));
        Assert.Equal("max-age=60", answer.Header("Cache-Control"));
        Assert.Equal("Hello, HTTP", Title(answer));
    }

    [Fact]
    public async Task AMatchingIfNoneMatchIs304WithoutABody()
    {
        var same = await Get("/articles/2", ("If-None-Match", "\"v1\""));
        Assert.Equal((304, "\"v1\"", ""), (same.Status, same.Header("ETag"), same.Text));
        Assert.Equal(200, (await Get("/articles/2", ("If-None-Match", "\"v0\""))).Status);
    }

    [Fact]
    public async Task HeadGivesTheSameHeaders()
    {
        var answer = await api.Send("HEAD", "/articles/1");
        Assert.Equal((200, "\"v1\""), (answer.Status, answer.Header("ETag")));
        Assert.Equal("max-age=60", answer.Header("Cache-Control"));
    }

    [Fact]
    public async Task UnknownArticlesAre404()
    {
        Assert.Equal(404, (await Get("/articles/99")).Status);
        Assert.Equal(404, (await Put(99, "t")).Status);
        Assert.Equal(200, (await Get("/articles/1")).Status);
    }

    [Fact]
    public async Task PutCreatesANewVersionWithANewETag()
    {
        var saved = await Put(1, "New");
        Assert.Equal((200, "\"v2\""), (saved.Status, saved.Header("ETag")));
        Assert.Equal(2, (int?)saved.Json["version"]);
        var again = await Get("/articles/1", ("If-None-Match", "\"v1\""));
        Assert.Equal((200, "New"), (again.Status, Title(again)));
    }

    [Fact]
    public async Task PutWithAStaleIfMatchIs412AndChangesNothing()
    {
        Assert.Equal(412, (await Put(2, "Lost", ("If-Match", "\"v7\""))).Status);
        Assert.Equal("Caching", Title(await Get("/articles/2")));
        Assert.Equal(200, (await Put(2, "Kept", ("If-Match", "\"v1\""))).Status);
    }

    [Fact]
    public async Task MethodsAndContentTypesThatAreNotSupportedSaySo()
    {
        var deleted = await api.Send("DELETE", "/articles/1");
        Assert.Equal(405, deleted.Status);
        Assert.Contains("GET", deleted.Header("Allow"));
        using var text = new StringContent("title=x", Encoding.UTF8, "text/plain");
        using var refused = await api.Client.PutAsync("/articles/1", text);
        Assert.Equal(415, (int)refused.StatusCode);
    }
}

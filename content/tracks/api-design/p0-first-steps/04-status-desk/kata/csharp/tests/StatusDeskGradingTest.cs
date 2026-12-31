using Xunit;

namespace Dojo.Tests;

public class StatusDeskGradingTest
{
    private const string CollectionAllow = "GET, HEAD, POST, OPTIONS";
    private const string ItemAllow = "GET, HEAD, PUT, PATCH, DELETE, OPTIONS";

    private readonly ArticlesApi api = new();

    public StatusDeskGradingTest()
    {
        api.Seed(1, "Status codes");
        api.Seed(2, "Idempotency");
    }

    private Response Send(Method method, string path, string? token = null, string? body = null) =>
        api.Handle(new Request(method, path, token, body));

    private Response Read(string path) => Send(Method.Get, path, "reader");

    private Response Write(Method method, string path, string? title = null, string? ifMatch = null) =>
        api.Handle(new Request(method, path, "writer", title, ifMatch));

    [Fact]
    public void SafeAndIdempotentMethods()
    {
        var all = Enum.GetValues<Method>();
        Assert.Equal([Method.Get, Method.Head, Method.Options], all.Where(Methods.IsSafe));
        Assert.Equal([Method.Post, Method.Patch], all.Where(method => !Methods.IsIdempotent(method)));
    }

    [Theory]
    [InlineData(Method.Put, false, true)]
    [InlineData(Method.Delete, false, true)]
    [InlineData(Method.Post, false, false)]
    [InlineData(Method.Post, true, true)]
    [InlineData(Method.Patch, false, false)]
    public void RetriesNeedIdempotencyOrAKey(Method method, bool hasKey, bool mayRetry) =>
        Assert.Equal(mayRetry, Methods.MayRetry(method, hasKey));

    [Theory]
    [InlineData("/books")]
    [InlineData("/articles/")]
    [InlineData("/articles/abc")]
    [InlineData("/articles/0")]
    [InlineData("/articles/1/comments")]
    public void UnknownPathsAre404BeforeAnythingElse(string path) =>
        Assert.Equal(new Response(404), Send(Method.Get, path));

    [Fact]
    public void MissingOrUnknownTokensAre401WithAChallenge()
    {
        var challenge = new Response(401, "", ("WWW-Authenticate", "Bearer"));
        Assert.Equal(challenge, Send(Method.Get, "/articles/1"));
        Assert.Equal(challenge, Send(Method.Delete, "/articles", "admin"));
    }

    [Fact]
    public void ListsIdsInOrderAndHeadHasNoBody()
    {
        api.Seed(10, "Caching");
        Assert.Equal(new Response(200, "1,2,10"), Read("/articles"));
        Assert.Equal(new Response(200), Send(Method.Head, "/articles", "reader"));
    }

    [Fact]
    public void AnItemHasAnETagAndHeadHasNoBody()
    {
        Assert.Equal(new Response(200, "Idempotency", ("ETag", "\"v1\"")), Read("/articles/2"));
        Assert.Equal(new Response(200, "", ("ETag", "\"v1\"")), Send(Method.Head, "/articles/2", "reader"));
    }

    [Fact]
    public void AMissingItemIs404()
    {
        Assert.Equal(new Response(404), Read("/articles/7"));
        Assert.Equal(new Response(404), Write(Method.Patch, "/articles/7", "x"));
    }

    [Fact]
    public void OptionsListsTheMethods()
    {
        Assert.Equal(new Response(204, "", ("Allow", CollectionAllow)), Send(Method.Options, "/articles", "reader"));
        Assert.Equal(new Response(204, "", ("Allow", ItemAllow)), Send(Method.Options, "/articles/9", "reader"));
    }

    [Fact]
    public void AMethodTheResourceDoesNotSupportIs405WithAllow()
    {
        Assert.Equal(new Response(405, "", ("Allow", CollectionAllow)), Write(Method.Delete, "/articles"));
        Assert.Equal(new Response(405, "", ("Allow", ItemAllow)), Send(Method.Post, "/articles/1", "reader"));
    }

    [Theory]
    [InlineData(Method.Post, "/articles")]
    [InlineData(Method.Delete, "/articles/1")]
    [InlineData(Method.Delete, "/articles/99")]
    public void ReadersMayNotWrite(Method method, string path) =>
        Assert.Equal(new Response(403), Send(method, path, "reader", "New"));

    [Fact]
    public void PostCreatesWithALocation()
    {
        Assert.Equal(
            new Response(201, "Pagination", ("Location", "/articles/3"), ("ETag", "\"v1\"")),
            Write(Method.Post, "/articles", "  Pagination "));
        Assert.Equal("Pagination", Read("/articles/3").Body);
    }

    [Fact]
    public void PostIsNotIdempotent()
    {
        Write(Method.Post, "/articles", "Pagination");
        Assert.Equal(409, Write(Method.Post, "/articles", "PAGINATION").Status);
        Assert.Equal("1,2,3", Read("/articles").Body);
    }

    [Fact]
    public void InvalidTitlesAre422AndCreateNothing()
    {
        Assert.All(
            [null, "", "   ", new string('x', 81)],
            title => Assert.Equal(new Response(422), Write(Method.Post, "/articles", title)));
        Assert.Equal(201, Write(Method.Post, "/articles", new string('x', 80)).Status);
        Assert.Equal("1,2,3", Read("/articles").Body);
    }

    [Fact]
    public void PutReplacesAndBumpsTheVersion()
    {
        var replaced = new Response(200, "Status codes, revised", ("ETag", "\"v2\""));
        Assert.Equal(replaced, Write(Method.Put, "/articles/1", "Status codes, revised"));
        Assert.Equal(replaced, Read("/articles/1"));
    }

    [Fact]
    public void PutOnAMissingItemCreatesIt()
    {
        Assert.Equal(
            new Response(201, "Webhooks", ("Location", "/articles/40"), ("ETag", "\"v1\"")),
            Write(Method.Put, "/articles/40", "Webhooks"));
        Assert.Equal(
            new Response(201, "Versioning", ("Location", "/articles/41"), ("ETag", "\"v1\"")),
            Write(Method.Post, "/articles", "Versioning"));
    }

    [Fact]
    public void DeletedIdsAreNotUsedAgain()
    {
        Write(Method.Delete, "/articles/2");
        Assert.Contains(("Location", "/articles/3"), Write(Method.Post, "/articles", "New").Headers);
    }

    [Fact]
    public void AnArticleMayKeepItsOwnTitleButNotTakeAnother()
    {
        Assert.Equal(200, Write(Method.Patch, "/articles/2", "idempotency").Status);
        Assert.Equal(new Response(409), Write(Method.Put, "/articles/2", "Status Codes"));
        Assert.Equal(new Response(422), Write(Method.Put, "/articles/2", " "));
    }

    [Fact]
    public void DeleteIs204Then404()
    {
        Assert.Equal(new Response(204), Write(Method.Delete, "/articles/2"));
        Assert.Equal(new Response(404), Read("/articles/2"));
        Assert.Equal(new Response(404), Write(Method.Delete, "/articles/2"));
    }

    [Fact]
    public void AStaleIfMatchIs412AndChangesNothing()
    {
        Write(Method.Put, "/articles/1", "Second version");
        Assert.Equal(new Response(412), Write(Method.Put, "/articles/1", "Lost update", "\"v1\""));
        Assert.Equal("Second version", Read("/articles/1").Body);
        Assert.Equal(
            new Response(200, "Third version", ("ETag", "\"v3\"")),
            Write(Method.Patch, "/articles/1", "Third version", "\"v2\""));
    }

    [Fact]
    public void IfMatchGuardsDeletesAndCreations()
    {
        Assert.Equal(new Response(412), Write(Method.Delete, "/articles/1", ifMatch: "\"v9\""));
        Assert.Equal(new Response(412), Write(Method.Put, "/articles/50", "New", "\"v1\""));
        Assert.Equal(new Response(404), Write(Method.Patch, "/articles/50", "New", "\"v1\""));
        Assert.Equal(new Response(204), Write(Method.Delete, "/articles/1", ifMatch: "\"v1\""));
    }
}

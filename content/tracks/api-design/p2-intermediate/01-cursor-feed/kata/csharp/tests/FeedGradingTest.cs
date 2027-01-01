using System.Text.Json.Nodes;
using Xunit;

namespace Dojo.Tests;

public sealed class FeedGradingTest : IDisposable
{
    private readonly EventStore store = new();
    private readonly TestApi api;

    public FeedGradingTest() => api = new(builder => FeedApi.Build(builder, store));

    public void Dispose() => api.Dispose();

    /// <summary>The seeded ids, computed from how EventStore seeds them.</summary>
    private static IEnumerable<int> Seeded(string? type = null)
    {
        string[] types = ["order.created", "order.paid", "order.shipped"];
        return Enumerable.Range(1, 50)
            .Where(i => type is null || types[i % 3] == type)
            .OrderByDescending(i => i * 7 % 50 / 2)
            .ThenByDescending(i => i);
    }

    private async Task<Answer> Page(string query)
    {
        var answer = await api.Send("GET", $"/events?{query}");
        Assert.Equal(200, answer.Status);
        return answer;
    }

    private static string? Next(Answer page) => (string?)page.Json["nextCursor"];

    private static IEnumerable<int> Ids(Answer page) =>
        Assert.IsType<JsonArray>(page.Json["data"]).Select(e => (int?)e?["id"] ?? 0);

    /// <summary>Every id from the first page to the last.</summary>
    private async Task<List<int>> Walk(string query, Action? between = null)
    {
        var page = await Page(query);
        var seen = Ids(page).ToList();
        between?.Invoke();
        for (var guard = 0; Next(page) is { } cursor && guard < 200; guard++)
        {
            page = await Page($"{query}&cursor={cursor}");
            seen.AddRange(Ids(page));
        }

        return seen;
    }

    private static JsonNode Problem(Answer answer, string type)
    {
        Assert.Equal(400, answer.Status);
        Assert.StartsWith("application/problem+json", answer.Header("Content-Type"));
        Assert.Equal($"https://api.dojo.example/problems/{type}", (string?)answer.Json["type"]);
        return answer.Json;
    }

    [Fact]
    public async Task TheFeedIsNewestFirstByTimeThenId() => Assert.Equal(Seeded(), await Walk("limit=100"));

    [Fact]
    public async Task WalkingSmallPagesVisitsEveryEventOnceInOrder() =>
        Assert.Equal(Seeded("order.paid"), await Walk("type=order.paid&limit=3"));

    [Fact]
    public async Task EventsThatArriveBetweenTwoPagesNeitherRepeatNorHideOlderOnes()
    {
        var seen = await Walk("limit=7", () =>
        {
            store.Append("order.created", "order-9001");
            store.Append("order.paid", "order-9001");
            store.Append("order.created", "order-9002");
        });
        Assert.Equal(Seeded(), seen);
    }

    [Fact]
    public async Task TheCursorIsOpaqueAndComesWithANextLink()
    {
        var first = await Page("type=order.shipped&limit=4");
        var cursor = Next(first) ?? "";
        Assert.DoesNotMatch("^\\d*$", cursor);
        Assert.DoesNotContain("offset", cursor);
        var link = first.Header("Link");
        Assert.StartsWith("<http", link);
        Assert.EndsWith("rel=\"next\"", link);
        Assert.Contains($"cursor={cursor}", link);
        Assert.Contains("type=order.shipped", link);
        Assert.Contains("limit=4", link);
    }

    [Fact]
    public async Task TheLastPageHasANullCursorAndNoLink()
    {
        var last = await Page("type=order.shipped&limit=100");
        Assert.Null(Next(last));
        Assert.Equal("", last.Header("Link"));
        Assert.Equal(Seeded("order.shipped").Count(), Ids(last).Count());
    }

    [Fact]
    public async Task APageThatEndsExactlyAtTheLastEventIsTheLast() => Assert.Null(Next(await Page("limit=50")));

    [Fact]
    public async Task ACursorOnlyWorksWithTheFilterItWasIssuedFor()
    {
        var cursor = Next(await Page("type=order.paid&limit=2"));
        Problem(await api.Send("GET", $"/events?type=order.shipped&cursor={cursor}"), "invalid-cursor");
        Problem(await api.Send("GET", $"/events?cursor={cursor}"), "invalid-cursor");
        await Page($"type=order.paid&limit=2&cursor={cursor}");
    }

    [Theory]
    [InlineData("%%%")]
    [InlineData("aGVsbG8")]
    [InlineData("12")]
    [InlineData("djF8eHx5fHo")]
    public async Task AGarbageOrTamperedCursorIsA400Problem(string cursor) =>
        Problem(await api.Send("GET", $"/events?cursor={Uri.EscapeDataString(cursor)}"), "invalid-cursor");

    [Fact]
    public async Task TheLimitIsBetween1And100WithADefaultOf20()
    {
        Assert.Equal(20, Ids(await Page("")).Count());
        foreach (var limit in new[] { 0, 101 })
        {
            var problem = Problem(await api.Send("GET", $"/events?limit={limit}"), "invalid-parameter");
            Assert.Equal("limit", (string?)problem["parameter"]);
        }
    }
}

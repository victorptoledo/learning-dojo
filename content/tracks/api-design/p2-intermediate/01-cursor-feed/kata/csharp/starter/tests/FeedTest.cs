using Xunit;

namespace Dojo.Tests;

public sealed class FeedTest : IDisposable
{
    private readonly TestApi api = new(builder => FeedApi.Build(builder, new EventStore()));

    public void Dispose() => api.Dispose();

    [Fact]
    public async Task TheFirstPageHasTwentyEventsAndANextCursor()
    {
        var answer = await api.Send("GET", "/events");
        Assert.Equal(200, answer.Status);
        Assert.Equal(20, answer.Json["data"]?.AsArray().Count);
        Assert.False(string.IsNullOrEmpty((string?)answer.Json["nextCursor"]));
    }

    [Fact]
    public async Task AGarbageCursorIsA400() =>
        Assert.Equal(400, (await api.Send("GET", "/events?cursor=not+a+cursor")).Status);
}

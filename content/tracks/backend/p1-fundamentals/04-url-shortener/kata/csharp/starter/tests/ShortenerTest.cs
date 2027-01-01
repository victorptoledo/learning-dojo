using Xunit;

namespace Dojo.Tests;

public sealed class ShortenerTest : IDisposable
{
    private readonly TestApi api = new(builder => LinksApi.Build(builder, new Shortener()));

    public void Dispose() => api.Dispose();

    [Fact]
    public async Task AShortLinkRedirects()
    {
        var created = await api.Send("POST", "/links", """{"url": "https://example.com"}""");
        Assert.Equal(201, created.Status);
        Assert.Equal(302, (await api.Send("GET", $"/{created.Json["code"]}")).Status);
    }
}

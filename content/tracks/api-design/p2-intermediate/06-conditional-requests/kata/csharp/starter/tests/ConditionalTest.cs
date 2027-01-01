using Xunit;

namespace Dojo.Tests;

public sealed class ConditionalTest : IDisposable
{
    private readonly TestApi api = new(builder => DocumentsApi.Build(builder, new DocumentStore()));

    public void Dispose() => api.Dispose();

    [Fact]
    public async Task ADocumentComesWithAnETag()
    {
        var answer = await api.Send("GET", "/documents/readme");
        Assert.Equal(200, answer.Status);
        Assert.NotEqual("", answer.Header("ETag"));
    }

    [Fact]
    public async Task TheSameETagBackIsA304()
    {
        var etag = (await api.Send("GET", "/documents/license")).Header("ETag");
        var again = await api.Send("GET", "/documents/license", null, ("If-None-Match", etag));
        Assert.Equal(304, again.Status);
    }
}

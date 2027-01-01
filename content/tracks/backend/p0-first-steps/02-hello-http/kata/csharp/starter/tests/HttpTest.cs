using Xunit;

namespace Dojo.Tests;

public sealed class HttpTest : IDisposable
{
    private readonly TestApi api = new(builder => ArticlesApi.Build(builder, new ArticleStore()));

    public void Dispose() => api.Dispose();

    [Fact]
    public async Task AnArticleHasAnETag()
    {
        var answer = await api.Send("GET", "/articles/1");
        Assert.Equal(200, answer.Status);
        Assert.NotEqual("", answer.Header("ETag"));
    }
}

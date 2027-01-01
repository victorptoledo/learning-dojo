using Xunit;

namespace Dojo.Tests;

public class ArticlesApiTest
{
    [Fact]
    public void ReadsAnArticle()
    {
        var api = new ArticlesApi();
        api.Seed(1, "Status codes");
        Assert.Equal(
            new Response(200, "Status codes", ("ETag", "\"v1\"")),
            api.Handle(new Request(Method.Get, "/articles/1", "reader")));
    }

    [Fact]
    public void AsksForCredentials() => Assert.Equal(
        new Response(401, "", ("WWW-Authenticate", "Bearer")),
        new ArticlesApi().Handle(new Request(Method.Get, "/articles")));
}

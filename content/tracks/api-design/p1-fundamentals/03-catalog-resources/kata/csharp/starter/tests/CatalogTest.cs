using Xunit;

namespace Dojo.Tests;

public sealed class CatalogTest : IDisposable
{
    private readonly TestApi api = new(builder => CatalogApi.Build(builder, new ProductStore()));

    public void Dispose() => api.Dispose();

    [Fact]
    public async Task OneProductIsAResourceOfItsOwn()
    {
        var answer = await api.Send("GET", "/products/1");
        Assert.Equal(200, answer.Status);
        Assert.Equal("Kettle", (string?)answer.Json["name"]);
    }

    [Fact]
    public async Task CreatingAProductAnswers201()
    {
        var answer = await api.Send("POST", "/products", """{"name": "Teapot", "category": "kitchen", "priceCents": 1599}""");
        Assert.Equal(201, answer.Status);
    }
}

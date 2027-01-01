using Xunit;

namespace Dojo.Tests;

public sealed class CatalogGradingTest : IDisposable
{
    private const string Rake = """{"name":"Rake","category":"garden","priceCents":999}""";

    private readonly TestApi api = new(builder => CatalogApi.Build(builder, new ProductStore()));

    public void Dispose() => api.Dispose();

    private async Task<int> Status(string method, string path, string? json = null) =>
        (await api.Send(method, path, json)).Status;

    private static IEnumerable<string?> Names(Answer answer) =>
        answer.Json.AsArray().Select(product => (string?)product?["name"]);

    [Fact]
    public async Task TheCollectionListsEveryProductById()
    {
        var answer = await api.Send("GET", "/products");
        Assert.Equal(200, answer.Status);
        Assert.Equal(["Kettle", "Toaster", "Desk lamp"], Names(answer));
    }

    [Fact]
    public async Task TheCollectionIsFilteredWithAQueryParameter()
    {
        Assert.Equal(["Kettle", "Toaster"], Names(await api.Send("GET", "/products?category=kitchen")));
        var nothing = await api.Send("GET", "/products?category=no-such-category");
        Assert.Equal(200, nothing.Status);
        Assert.Equal("[]", nothing.Text);
    }

    [Fact]
    public async Task OneProductIsReadByItsId()
    {
        var answer = await api.Send("GET", "/products/3");
        Assert.Equal(200, answer.Status);
        Assert.Equal("""{"id":3,"name":"Desk lamp","category":"lighting","priceCents":1999}""", answer.Json.ToJsonString());
    }

    [Fact]
    public async Task AnUnknownProductIs404Not200WithAnErrorFlag() =>
        Assert.Equal(404, await Status("GET", "/products/987654"));

    [Fact]
    public async Task CreatingAnswers201WithTheLocationOfTheNewResource()
    {
        var created = await api.Send("POST", "/products", Rake);
        Assert.Equal(201, created.Status);
        Assert.Equal("Rake", (string?)created.Json["name"]);
        var location = created.Header("Location");
        Assert.StartsWith("http", location);
        Assert.EndsWith("/products/4", location);
        Assert.Equal(created.Text, (await api.Send("GET", location)).Text);
    }

    [Theory]
    [InlineData("""{"name": "", "category": "garden", "priceCents": 1}""")]
    [InlineData("""{"name": "Rake", "category": "  ", "priceCents": 1}""")]
    [InlineData("""{"name": "Rake", "category": "garden", "priceCents": -1}""")]
    [InlineData("""{"name": "Rake", "category": "garden"}""")]
    [InlineData("{}")]
    public async Task InvalidInputIs400AndStoresNothing(string body)
    {
        Assert.Equal(400, await Status("POST", "/products", body));
        Assert.Equal(3, Names(await api.Send("GET", "/products")).Count());
    }

    [Fact]
    public async Task PutReplacesTheWholeProduct()
    {
        const string replacement = """{"name": "Whistling kettle", "category": "tea", "priceCents": 1799}""";
        var answer = await api.Send("PUT", "/products/1", replacement);
        Assert.Equal(200, answer.Status);
        Assert.Equal("""{"id":1,"name":"Whistling kettle","category":"tea","priceCents":1799}""", answer.Json.ToJsonString());
        Assert.Equal(answer.Text, (await api.Send("GET", "/products/1")).Text);
    }

    [Fact]
    public async Task PutIsAFullReplacementSoAMissingFieldIs400()
    {
        Assert.Equal(400, await Status("PUT", "/products/1", """{"name": "Whistling kettle"}"""));
        Assert.Equal("Kettle", (string?)(await api.Send("GET", "/products/1")).Json["name"]);
    }

    [Fact]
    public async Task PutOnAnUnknownProductIs404AndCreatesNothing()
    {
        Assert.Equal(404, await Status("PUT", "/products/987654", Rake));
        Assert.Equal(404, await Status("GET", "/products/987654"));
    }

    [Fact]
    public async Task DeleteAnswers204AndTheProductIsGone()
    {
        var deleted = await api.Send("DELETE", "/products/2");
        Assert.Equal((204, ""), (deleted.Status, deleted.Text));
        Assert.Equal(404, await Status("GET", "/products/2"));
        Assert.Equal(404, await Status("DELETE", "/products/2"));
    }

    [Fact]
    public async Task AMethodTheCollectionDoesNotSupportIs405() => Assert.Equal(405, await Status("DELETE", "/products"));

    [Theory]
    [InlineData("/getProducts")]
    [InlineData("/createProduct")]
    [InlineData("/deleteProduct")]
    public async Task TheRpcStyleEndpointsAreGone(string path) => Assert.Equal(404, await Status("POST", path, Rake));
}

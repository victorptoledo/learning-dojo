using Xunit;

namespace Dojo.Tests;

public sealed class OrdersTest : IDisposable
{
    private readonly TestApi api = new(builder => OrdersApi.Build(builder, new OrderStore()));

    public void Dispose() => api.Dispose();

    [Fact]
    public async Task TheFirstPageHasTenOrdersById()
    {
        var answer = await api.Send("GET", "/orders");
        Assert.Equal(200, answer.Status);
        var ids = answer.Json["items"]?.AsArray().Select(order => (int?)order?["id"]);
        Assert.Equal([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], ids);
        Assert.Equal((1, 10), ((int?)answer.Json["page"], (int?)answer.Json["size"]));
    }

    [Fact]
    public async Task AnUnknownOrderIsA404Problem()
    {
        var answer = await api.Send("GET", "/orders/999999");
        Assert.Equal(404, answer.Status);
        Assert.StartsWith("application/problem+json", answer.Header("Content-Type"));
    }
}

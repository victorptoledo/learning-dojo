using Xunit;

namespace Dojo.Tests;

public sealed class OutboxTest : IDisposable
{
    private readonly TestApi api = new(builder => OrdersApi.Build(builder, new OrderService(new Database())));

    public void Dispose() => api.Dispose();

    [Fact]
    public async Task AnOrderIsPlaced()
    {
        var answer = await api.Send("POST", "/orders", """{"customer": "visible", "totalCents": 100}""");
        Assert.Equal((201, """{"id":1}"""), (answer.Status, answer.Text));
    }
}

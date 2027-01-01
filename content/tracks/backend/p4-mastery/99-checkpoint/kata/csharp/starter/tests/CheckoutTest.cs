using Xunit;

namespace Dojo.Tests;

public sealed class CheckoutTest
{
    private const string Book = """
        {"customerName": "Ada Lovelace", "sku": "BOOK", "quantity": 1, "totalCents": 2500, "address": "1 Main St"}
        """;

    [Theory]
    [InlineData(0, "legacy")]
    [InlineData(100, "saga")]
    public async Task TheFlagChoosesWhoServesTheCheckout(int percent, string path)
    {
        var flags = new FlagStore();
        flags.Set(FlagStore.SagaCheckout, percent);
        using var orders = new Orders();
        var saga = new CheckoutSaga(orders, new SagaStore(), new FakeInventory(), new FakePayments(), new FakeShipping());
        using var api = new TestApi(builder =>
            CheckoutApi.Build(builder, new Rollout(flags), saga, new LegacyCheckout(orders), orders));
        var answer = await api.Send("POST", "/checkout", Book, ("X-User", "ada"));
        Assert.Equal(201, answer.Status);
        Assert.Equal(("CONFIRMED", path), ((string?)answer.Json["status"], (string?)answer.Json["path"]));
    }
}

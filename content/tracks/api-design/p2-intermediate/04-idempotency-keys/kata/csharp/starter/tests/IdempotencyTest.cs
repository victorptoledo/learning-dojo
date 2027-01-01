using Xunit;

namespace Dojo.Tests;

public sealed class IdempotencyTest : IDisposable
{
    private const string Payment = """{"account": "acct-1", "amountCents": 1000}""";

    private readonly TestApi api = new(builder => PaymentsApi.Build(builder, new Gateway(), new Ticker()));

    public void Dispose() => api.Dispose();

    [Fact]
    public async Task APaymentWithAKeyIsCreated()
    {
        var answer = await api.Send(
            "POST", "/payments", Payment, ("X-Api-Key", "shop-1"), ("Idempotency-Key", "visible-1"));
        Assert.Equal(201, answer.Status);
    }

    [Fact]
    public async Task APaymentWithoutAKeyIsRefused() =>
        Assert.Equal(400, (await api.Send("POST", "/payments", Payment, ("X-Api-Key", "shop-1"))).Status);
}

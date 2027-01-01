using Xunit;

namespace Dojo.Tests;

public sealed class PaymentsTest : IDisposable
{
    private readonly TestApi api = new(builder =>
        PaymentsApi.Build(builder, new PaymentService(new FakeGateway(), new PaymentStore())));

    public void Dispose() => api.Dispose();

    [Fact]
    public async Task APaymentIsCreated()
    {
        var answer = await api.Send(
            "POST", "/payments", """{"account": "acct-v", "amountCents": 100}""", ("Idempotency-Key", "key-visible"));
        Assert.Equal(201, answer.Status);
    }
}

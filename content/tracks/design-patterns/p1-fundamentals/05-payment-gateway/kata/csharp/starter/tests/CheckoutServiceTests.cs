using Xunit;

namespace Dojo.Tests;

/// <summary>
/// These tests describe the design you are refactoring towards, so the project does not
/// compile until IPaymentGateway, LegacyPayAdapter and the decorators exist (see README.md).
/// </summary>
public class CheckoutServiceTests
{
    /// <summary>An SDK that answers with the given status codes, one per call, and records the amounts.</summary>
    private sealed class ScriptedClient(params int[] statuses) : LegacyPayClient
    {
        private readonly Queue<int> statuses = new(statuses);

        public List<string> Amounts { get; } = [];

        public override int Submit(string account, string amount, string currencyCode)
        {
            Amounts.Add(amount);
            base.Submit(account, amount, currencyCode);
            return statuses.Count > 0 ? statuses.Dequeue() : Ok;
        }
    }

    [Fact]
    public void The_adapter_speaks_the_sdk_language()
    {
        var client = new ScriptedClient();
        IPaymentGateway gateway = new LegacyPayAdapter(client);
        Assert.Equal(new Receipt("LP-1", 1205), gateway.Charge(new Payment("acc-1", 1205, "EUR")));
        Assert.Equal(["12.05"], client.Amounts);
    }

    [Fact]
    public void Busy_providers_are_retried_and_counted()
    {
        var client = new ScriptedClient(LegacyPayClient.Busy, LegacyPayClient.Ok);
        var metered = new MeteredGateway(new RetryingGateway(new LegacyPayAdapter(client), 3));
        var checkout = new CheckoutService(metered);

        Assert.Equal("LP-2", checkout.Pay(new Payment("acc-1", 500, "EUR")).Reference);
        Assert.Equal(1, metered.Successes);
        Assert.Equal(0, metered.Failures);
    }

    [Fact]
    public void Declined_payments_are_not_retried()
    {
        var client = new ScriptedClient(LegacyPayClient.Declined, LegacyPayClient.Ok);
        var checkout = new CheckoutService(new RetryingGateway(new LegacyPayAdapter(client), 3));
        Assert.Throws<PaymentDeclinedException>(() => checkout.Pay(new Payment("acc-1", 500, "EUR")));
        Assert.Single(client.Amounts);
    }
}

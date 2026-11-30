using Xunit;
using static Dojo.Tests.GradingSupport;

namespace Dojo.Tests;

public class PaymentGradingTests
{
    private static readonly Payment ThePayment = new("acc-9", 2599, "EUR");

    /// <summary>The grader's own fake SDK: scripted status codes, recorded calls.</summary>
    private sealed class FakeSdk(params int[] statuses) : LegacyPayClient
    {
        private readonly Queue<int> statuses = new(statuses);

        public List<string> Calls { get; } = [];

        public override int Submit(string account, string amount, string currencyCode)
        {
            Calls.Add($"{account} {amount} {currencyCode}");
            base.Submit(account, amount, currencyCode);
            return statuses.Count > 0 ? statuses.Dequeue() : Ok;
        }
    }

    /// <summary>A gateway made of a lambda, to wrap with the decorators.</summary>
    private sealed class FnGateway(Func<Payment, Receipt> charge) : IPaymentGateway
    {
        public Receipt Charge(Payment payment) => charge(payment);
    }

    [Fact]
    public void The_adapter_translates_amounts_and_status_codes()
    {
        var sdk = new FakeSdk(LegacyPayClient.Ok, LegacyPayClient.Declined, LegacyPayClient.Busy, LegacyPayClient.Ok);
        var adapter = new LegacyPayAdapter(sdk);
        Assert.Equal(new Receipt("LP-1", 2599), adapter.Charge(ThePayment));
        Assert.Throws<PaymentDeclinedException>(() => adapter.Charge(ThePayment));
        Assert.Throws<GatewayUnavailableException>(() => adapter.Charge(ThePayment));
        Assert.Equal(new Receipt("LP-4", 7), adapter.Charge(new Payment("acc-2", 7, "USD")));
        adapter.Charge(new Payment("acc-3", 100_000, "GBP"));
        Assert.Equal(["acc-9 25.99 EUR", "acc-9 25.99 EUR", "acc-9 25.99 EUR", "acc-2 0.07 USD", "acc-3 1000.00 GBP"], sdk.Calls);
    }

    [Fact]
    public void Retrying_stops_at_the_first_success_or_the_last_attempt()
    {
        var sdk = new FakeSdk(LegacyPayClient.Busy, LegacyPayClient.Busy, LegacyPayClient.Ok);
        Assert.Equal("LP-3", new RetryingGateway(new LegacyPayAdapter(sdk), 3).Charge(ThePayment).Reference);

        var alwaysBusy = new FakeSdk(LegacyPayClient.Busy, LegacyPayClient.Busy, LegacyPayClient.Busy, LegacyPayClient.Busy);
        Assert.Throws<GatewayUnavailableException>(() => new RetryingGateway(new LegacyPayAdapter(alwaysBusy), 2).Charge(ThePayment));
        Assert.Equal(2, alwaysBusy.Calls.Count);
        Assert.ThrowsAny<ArgumentException>(() => new RetryingGateway(new FnGateway(_ => new Receipt("x", 1)), 0));
    }

    [Fact]
    public void Retrying_never_repeats_a_declined_payment()
    {
        var calls = 0;
        var declining = new FnGateway(_ =>
        {
            calls++;
            throw new PaymentDeclinedException("no");
        });
        Assert.Throws<PaymentDeclinedException>(() => new RetryingGateway(declining, 5).Charge(ThePayment));
        Assert.Equal(1, calls);
    }

    [Fact]
    public void Decorators_wrap_any_gateway_and_their_order_matters()
    {
        var outside = new MeteredGateway(new RetryingGateway(new LegacyPayAdapter(
            new FakeSdk(LegacyPayClient.Busy, LegacyPayClient.Busy, LegacyPayClient.Ok)), 3));
        outside.Charge(ThePayment);
        Assert.Equal((1, 0), (outside.Successes, outside.Failures));

        var inside = new MeteredGateway(new LegacyPayAdapter(
            new FakeSdk(LegacyPayClient.Busy, LegacyPayClient.Busy, LegacyPayClient.Ok)));
        new RetryingGateway(inside, 3).Charge(ThePayment);
        Assert.Equal((1, 2), (inside.Successes, inside.Failures));
    }

    [Fact]
    public void The_metered_gateway_rethrows_what_it_counts()
    {
        var boom = new PaymentDeclinedException("declined");
        var metered = new MeteredGateway(new FnGateway(_ => throw boom));
        Assert.Same(boom, Assert.Throws<PaymentDeclinedException>(() => metered.Charge(ThePayment)));
        Assert.Equal(1, metered.Failures);
    }

    [Fact]
    public void Checkout_validates_and_delegates()
    {
        var seen = new List<Payment>();
        var checkout = new CheckoutService(new FnGateway(payment =>
        {
            seen.Add(payment);
            return new Receipt("R-1", payment.Cents);
        }));
        Assert.Equal(new Receipt("R-1", 2599), checkout.Pay(ThePayment));
        Assert.ThrowsAny<ArgumentException>(() => checkout.Pay(new Payment("acc", 0, "EUR")));
        Assert.Equal([ThePayment], seen);
    }

    [Fact]
    public void Structure_only_the_adapter_knows_the_sdk()
    {
        Assert.True(typeof(IPaymentGateway).IsInterface, "IPaymentGateway must be an interface");
        foreach (var type in new[] { typeof(LegacyPayAdapter), typeof(RetryingGateway), typeof(MeteredGateway) })
        {
            Assert.True(typeof(IPaymentGateway).IsAssignableFrom(type), $"{type.Name} must implement IPaymentGateway");
        }
        Assert.True(
            InstanceFieldTypes(typeof(CheckoutService)).SequenceEqual([typeof(IPaymentGateway)]),
            "CheckoutService should hold only an IPaymentGateway");
        foreach (var file in new[] { "CheckoutService.cs", "RetryingGateway.cs", "MeteredGateway.cs" })
        {
            Assert.False(Code(file).Contains("LegacyPayClient"), $"{file} must not know the SDK: that is the adapter's job");
        }
        Assert.Contains(typeof(IPaymentGateway), InstanceFieldTypes(typeof(RetryingGateway)));
        Assert.Contains(typeof(IPaymentGateway), InstanceFieldTypes(typeof(MeteredGateway)));
    }
}

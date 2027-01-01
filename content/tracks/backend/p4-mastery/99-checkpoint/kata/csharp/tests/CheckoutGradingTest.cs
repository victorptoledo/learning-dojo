using Xunit;

namespace Dojo.Tests;

/// <summary>Each test starts with empty tables, fresh fake services and the flag off.</summary>
public sealed class CheckoutGradingTest : IDisposable
{
    private readonly Orders orders = new();
    private readonly SagaStore sagas = new();
    private readonly FakeInventory inventory = new();
    private readonly FakePayments payments = new();
    private readonly FakeShipping shipping = new();
    private readonly FlagStore flags = new();
    private readonly Rollout rollout;
    private readonly CheckoutSaga saga;
    private readonly LegacyCheckout legacy;
    private readonly OrderBackfill backfill;

    public CheckoutGradingTest()
    {
        rollout = new Rollout(flags);
        saga = new CheckoutSaga(orders, sagas, inventory, payments, shipping);
        legacy = new LegacyCheckout(orders);
        backfill = new OrderBackfill(orders);
    }

    public void Dispose() => orders.Dispose();

    private TestApi Serve() => new(builder => CheckoutApi.Build(builder, rollout, saga, legacy, orders));

    private static CheckoutRequest Request(string sku = "BOOK", int quantity = 1, string address = "1 Main St") =>
        new("Ada Lovelace", sku, quantity, 2500L * quantity, address);

    private Order Order(long id) => orders.Find(id)!;

    private long OldRow(string customerName, string? customer = null) =>
        orders.Add(Request(), customerName, customer, OrderStatus.Confirmed);

    // The saga

    [Fact]
    public async Task ACheckoutReservesChargesShipsAndConfirms()
    {
        var result = await saga.StartAsync(Request(quantity: 3));
        Assert.Equal((OrderStatus.Confirmed, null, "saga"), (result.Status, result.Reason, result.Path));
        var saved = Assert.Single(sagas.All());
        Assert.Equal((SagaStep.Done, result.OrderId), (saved.Step, saved.OrderId));
        Assert.Equal(97, inventory.Stock["BOOK"]);
        Assert.Equal(7500, payments.CapturedCents);
        Assert.Equal(saved.Id, Assert.Single(shipping.Scheduled).Key); // the key is the id of the saga
        var order = Order(result.OrderId);
        Assert.Equal(OrderStatus.Confirmed, order.Status);
        Assert.Equal(("Ada Lovelace", "Ada Lovelace"), (order.CustomerName, order.Customer));
    }

    [Fact]
    public async Task OutOfStockCancelsWithoutCharging()
    {
        var result = await saga.StartAsync(Request("LAMP", 3));
        Assert.Equal((OrderStatus.Cancelled, "out of stock"), (result.Status, result.Reason));
        Assert.Equal(0, payments.Calls);
        Assert.Equal(2, inventory.Stock["LAMP"]);
        Assert.Equal(SagaStep.Compensated, Assert.Single(sagas.All()).Step);
        Assert.Equal("out of stock", Order(result.OrderId).Reason);
    }

    [Fact]
    public async Task ADeclinedCardReleasesTheStock()
    {
        payments.DeclineNext = true;
        var result = await saga.StartAsync(Request("LAMP", 2));
        Assert.Equal((OrderStatus.Cancelled, "card declined"), (result.Status, result.Reason));
        Assert.Equal(2, inventory.Stock["LAMP"]);
        Assert.Empty(inventory.Reservations);
        Assert.Equal(0, payments.CapturedCents);
        Assert.Equal(OrderStatus.Cancelled, Order(result.OrderId).Status);
    }

    [Fact]
    public async Task AnUndeliverableAddressRefundsAndReleases()
    {
        var result = await saga.StartAsync(Request(address: "7 Coral Way, Atlantis"));
        Assert.Equal((OrderStatus.Cancelled, "undeliverable"), (result.Status, result.Reason));
        var saved = Assert.Single(sagas.All());
        Assert.Equal([saved.Id], payments.Refunded);
        Assert.Equal(100, inventory.Stock["BOOK"]);
        Assert.Empty(shipping.Scheduled);
        Assert.Equal(SagaStep.Shipping, saved.FailedAt);
    }

    [Fact]
    public async Task ACrashAfterTheChargeResumesWithoutChargingTwice()
    {
        payments.CrashAfterNextCharge = true;
        await Assert.ThrowsAsync<CrashException>(() => saga.StartAsync(Request()));
        var saved = Assert.Single(sagas.All());
        Assert.Equal(SagaStep.Charging, saved.Step); // each step is saved on its own
        Assert.Equal(OrderStatus.Pending, Order(saved.OrderId).Status);

        Assert.Equal(1, await saga.ResumeStuckAsync());
        Assert.Equal(2, payments.Calls); // the charge is sent again with the same key
        Assert.Equal(2500, payments.CapturedCents); // and the payment service charges once
        Assert.Equal(99, inventory.Stock["BOOK"]);
        Assert.Single(shipping.Scheduled);
        Assert.Equal(OrderStatus.Confirmed, Order(saved.OrderId).Status);
        Assert.Equal(SagaStep.Done, Assert.Single(sagas.All()).Step);
        Assert.Equal(0, await saga.ResumeStuckAsync()); // a finished saga is not stuck
    }

    [Fact]
    public async Task ACrashWhileCompensatingIsFinishedByTheNextRun()
    {
        inventory.CrashOnNextRelease = true;
        await Assert.ThrowsAsync<CrashException>(() => saga.StartAsync(Request(quantity: 4, address: "Atlantis")));
        var saved = Assert.Single(sagas.All());
        Assert.Equal((SagaStep.Compensating, "undeliverable"), (saved.Step, saved.Reason));

        Assert.Equal(1, await saga.ResumeStuckAsync());
        Assert.Equal(100, inventory.Stock["BOOK"]); // the stock comes back exactly once
        Assert.Equal(0, payments.CapturedCents);
        var order = Order(saved.OrderId);
        Assert.Equal((OrderStatus.Cancelled, "undeliverable"), (order.Status, order.Reason));
        Assert.Equal(SagaStep.Compensated, Assert.Single(sagas.All()).Step);
    }

    [Fact]
    public async Task ResumingAFinishedSagaOnlyReportsIt()
    {
        var first = await saga.StartAsync(Request());
        Assert.Equal(first, await saga.ResumeAsync(Assert.Single(sagas.All()).Id));
        Assert.Equal(1, payments.Calls);
        Assert.Equal(99, inventory.Stock["BOOK"]);
    }

    // Expand and contract

    [Fact]
    public void TheMonolithWritesBothColumnsToo()
    {
        var result = legacy.Checkout(Request());
        Assert.Equal("legacy", result.Path);
        var order = Order(result.OrderId);
        Assert.Equal(("Ada Lovelace", "Ada Lovelace"), (order.CustomerName, order.Customer));
    }

    [Fact]
    public void TheBackfillCopiesOldRowsInBatchesAndNeverOverwrites()
    {
        string[] names = ["Customer 1", "Customer 2", "Customer 3", "Customer 4", "Customer 5"];
        List<long> old = [.. names[..3].Select(name => OldRow(name))];
        var both = OldRow("Old Name", "New Name");
        old.AddRange(names[3..].Select(name => OldRow(name)));

        Assert.Equal(5, backfill.Remaining());
        Assert.Equal(2, backfill.RunBatch(2));
        Assert.Equal(["Customer 1", "Customer 2", null, null, null], old.Select(id => Order(id).Customer));
        Assert.Equal(3, backfill.Remaining());
        Assert.Equal((2, 1, 0), (backfill.RunBatch(2), backfill.RunBatch(2), backfill.RunBatch(2)));
        Assert.Equal(0, backfill.Remaining());
        Assert.Equal(names, old.Select(id => Order(id).Customer));
        Assert.Equal("New Name", Order(both).Customer);
    }

    [Fact]
    public async Task ReadsPreferTheNewColumnAndFallBackToTheOldOne()
    {
        using var api = Serve();
        var notYet = await api.Send("GET", $"/orders/{OldRow("Grace Hopper")}");
        Assert.Equal(200, notYet.Status);
        Assert.Equal(("Grace Hopper", "CONFIRMED"), ((string?)notYet.Json["customer"], (string?)notYet.Json["status"]));
        var both = await api.Send("GET", $"/orders/{OldRow("Old Name", "New Name")}");
        Assert.Equal("New Name", (string?)both.Json["customer"]);
        Assert.Equal(404, (await api.Send("GET", "/orders/999999")).Status);
    }

    // Feature flags

    [Theory]
    [InlineData("ada", 4)]
    [InlineData("bob", 44)]
    [InlineData("carol", 91)]
    [InlineData("josé", 0)]
    [InlineData("李雷", 66)]
    public void TheBucketOfAUserDecides(string user, int bucket)
    {
        flags.Set("new-search", bucket);
        Assert.False(rollout.Enabled("new-search", user));
        flags.Set("new-search", bucket + 1);
        Assert.True(rollout.Enabled("new-search", user));
    }

    [Fact]
    public void RaisingThePercentageOnlyAddsUsers()
    {
        HashSet<string> EnabledUsers() =>
            [.. Enumerable.Range(0, 1000).Select(i => $"user-{i}").Where(user => rollout.Enabled("new-search", user))];

        flags.Set("new-search", 25);
        var quarter = EnabledUsers();
        Assert.Equal(quarter, EnabledUsers());
        flags.Set("new-search", 50);
        var half = EnabledUsers();
        Assert.Equal((271, 533), (quarter.Count, half.Count));
        Assert.Subset(half, quarter);
    }

    [Fact]
    public void TheAllowListTheKillSwitchAndAnUnknownFlag()
    {
        flags.Set("beta", 0, "ada");
        Assert.True(rollout.Enabled("beta", "ada"));
        Assert.False(rollout.Enabled("beta", "bob"));
        flags.Set("beta", 100);
        Assert.True(rollout.Enabled("beta", "bob"));
        flags.Set("beta", 0);
        Assert.DoesNotContain(Enumerable.Range(0, 200), i => rollout.Enabled("beta", $"user-{i}"));
        Assert.False(rollout.Enabled("no-such-flag", "ada"));
    }

    // The endpoint

    [Fact]
    public async Task TheEndpointRoutesByFlagAndReportsACancelledCheckout()
    {
        flags.Set(FlagStore.SagaCheckout, 0, "ada");
        using var api = Serve();
        Task<Answer> Post(string user, string sku = "BOOK", int quantity = 1, string address = "1 Main St")
        {
            var body = $$"""
                {"customerName": "Ada", "sku": "{{sku}}", "quantity": {{quantity}}, "totalCents": 9000, "address": "{{address}}"}
                """;
            return user.Length > 0
                ? api.Send("POST", "/checkout", body, ("X-User", user))
                : api.Send("POST", "/checkout", body);
        }

        var cancelled = await Post("ada", "LAMP", 5);
        Assert.Equal(422, cancelled.Status);
        Assert.Equal(
            ("CANCELLED", "out of stock", "saga"),
            ((string?)cancelled.Json["status"], (string?)cancelled.Json["reason"], (string?)cancelled.Json["path"]));
        var order = await api.Send("GET", $"/orders/{cancelled.Json["orderId"]}");
        Assert.Equal("out of stock", (string?)order.Json["reason"]);

        var confirmed = await Post("bob");
        Assert.Equal((201, "legacy"), (confirmed.Status, (string?)confirmed.Json["path"]));
        Assert.Single(sagas.All()); // only the user in the rollout went through the saga

        Assert.Equal(400, (await Post("bob", quantity: 0)).Status);
        Assert.Equal(400, (await Post("ada", address: " ")).Status);
        Assert.Equal(400, (await Post("")).Status);
    }
}

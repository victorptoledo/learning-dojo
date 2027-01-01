using Xunit;

namespace Dojo.Tests;

public sealed class PaymentsGradingTest : IDisposable
{
    private readonly FakeGateway gateway = new();
    private readonly TestApi api;

    public PaymentsGradingTest() => api = Serve(gateway);

    public void Dispose() => api.Dispose();

    private static TestApi Serve(IPaymentGateway gateway) =>
        new(builder => PaymentsApi.Build(builder, new PaymentService(gateway, new PaymentStore())));

    private static Task<Answer> Pay(TestApi api, string? key, long cents = 2500, string account = "acct-1") =>
        api.Send(
            "POST",
            "/payments",
            $$"""{"account": "{{account}}", "amountCents": {{cents}}}""",
            key is null ? [] : [("Idempotency-Key", key)]);

    private Task<Answer> Pay(string? key, long cents = 2500, string account = "acct-1") =>
        Pay(api, key, cents, account);

    private static string? Detail(Answer answer) => (string?)answer.Json["detail"];

    [Fact]
    public async Task AFirstRequestChargesOnceAndCreatesThePayment()
    {
        var answer = await Pay("key-first");
        Assert.Equal((201, "false"), (answer.Status, answer.Header("Idempotent-Replayed")));
        Assert.EndsWith($"/payments/{answer.Json["id"]}", answer.Header("Location"));
        Assert.Equal((2500, "ch_1"), ((int?)answer.Json["amountCents"], (string?)answer.Json["chargeId"]));
        Assert.Equal(1, gateway.Charges);
    }

    [Fact]
    public async Task ARetryWithTheSameKeyReplaysWithoutChargingAgain()
    {
        var first = await Pay("key-retry");
        var second = await Pay("key-retry");
        Assert.Equal((201, "true"), (second.Status, second.Header("Idempotent-Replayed")));
        Assert.Equal(first.Text, second.Text);
        Assert.Equal(1, gateway.Charges);
    }

    [Fact]
    public async Task ReusingAKeyForAnotherRequestIs422()
    {
        Assert.Equal(201, (await Pay("key-reuse", 1000)).Status);
        foreach (var reused in new[] { await Pay("key-reuse", 9999), await Pay("key-reuse", 1000, "acct-2") })
        {
            Assert.Equal(
                (422, "this Idempotency-Key was used for a different request"), (reused.Status, Detail(reused)));
        }

        Assert.Equal(1, gateway.Charges);
    }

    [Fact]
    public async Task DifferentKeysAreDifferentPayments()
    {
        Assert.NotEqual((int?)(await Pay("key-a")).Json["id"], (int?)(await Pay("key-b")).Json["id"]);
        Assert.Equal(2, gateway.Charges);
    }

    [Fact]
    public async Task ADeclinedChargeIs402AndReplaysAs402WithoutCharging()
    {
        foreach (var declined in new[] { await Pay("key-declined", 1013), await Pay("key-declined", 1013) })
        {
            Assert.Equal((402, "card declined for acct-1"), (declined.Status, Detail(declined)));
        }

        Assert.Equal(1, gateway.Charges);
    }

    [Fact]
    public async Task TheKeyIsRequiredAndTheBodyValidated()
    {
        Assert.Equal(400, (await Pay(null)).Status);
        Assert.Equal(400, (await Pay(" ")).Status);
        Assert.Equal(400, (await Pay("key-invalid", account: " ")).Status);
        Assert.Equal(400, (await Pay("key-invalid", -5)).Status);
        Assert.Equal(0, gateway.Charges);
    }

    /// <summary>Charges only once the test lets it.</summary>
    private sealed class BlockedGateway : IPaymentGateway
    {
        public TaskCompletionSource Started { get; } = new(TaskCreationOptions.RunContinuationsAsynchronously);

        public TaskCompletionSource<string> Charge { get; } = new(TaskCreationOptions.RunContinuationsAsynchronously);

        public Task<string> ChargeAsync(string account, long amountCents)
        {
            Started.TrySetResult();
            return Charge.Task;
        }
    }

    [Fact]
    public async Task WhileTheFirstRequestRunsARepeatIs409AndAnotherRequest422()
    {
        var blocked = new BlockedGateway();
        using var slow = Serve(blocked);
        var patience = TimeSpan.FromSeconds(5);
        var first = Pay(slow, "key-slow");
        try
        {
            await blocked.Started.Task.WaitAsync(patience);
            Assert.Equal(409, (await Pay(slow, "key-slow").WaitAsync(patience)).Status);
            Assert.Equal(422, (await Pay(slow, "key-slow", 9999).WaitAsync(patience)).Status);
        }
        finally
        {
            blocked.Charge.SetResult("ch_late");
        }

        Assert.Equal(201, (await first).Status);
        Assert.Equal("true", (await Pay(slow, "key-slow")).Header("Idempotent-Replayed"));
    }

    [Fact]
    public async Task ConcurrentRequestsWithOneKeyChargeExactlyOnce()
    {
        var answers = await Task.WhenAll(Enumerable.Range(0, 10).Select(_ => Task.Run(() => Pay("key-race"))));
        var statuses = answers.Select(answer => answer.Status).ToList();
        Assert.Equal(1, gateway.Charges);
        Assert.All(statuses, status => Assert.Contains(status, new[] { 201, 409 }));
        Assert.Contains(201, statuses);
        Assert.Equal("true", (await Pay("key-race")).Header("Idempotent-Replayed"));
    }
}

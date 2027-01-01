using Xunit;

namespace Dojo.Tests;

public sealed class IdempotencyGradingTest : IDisposable
{
    private readonly Gateway gateway = new();
    private readonly Ticker ticker = new();
    private readonly TestApi api;

    public IdempotencyGradingTest() => api = new(builder => PaymentsApi.Build(builder, gateway, ticker));

    public void Dispose() => api.Dispose();

    private Task<Answer> Call(string path, string json, string? key = "key-1", string client = "shop-1") =>
        key is null
            ? api.Send("POST", path, json, ("X-Api-Key", client))
            : api.Send("POST", path, json, ("X-Api-Key", client), ("Idempotency-Key", key));

    private Task<Answer> Pay(int cents = 1000, string? key = "key-1", string client = "shop-1") =>
        Call("/payments", $$"""{"account": "acct-1", "amountCents": {{cents}}}""", key, client);

    private static string Replayed(Answer answer) => answer.Header("Idempotent-Replayed");

    private static Answer Problem(Answer answer, int status, string type)
    {
        Assert.Equal(status, answer.Status);
        Assert.StartsWith("application/problem+json", answer.Header("Content-Type"));
        Assert.Equal($"https://api.dojo.example/problems/{type}", (string?)answer.Json["type"]);
        return answer;
    }

    private static Func<Task<Reply>> Replies(int status) => () => Task.FromResult(new Reply(status, "body"));

    [Fact]
    public async Task ARetryWithTheSameKeyReplaysTheFirstAnswerWithoutChargingAgain()
    {
        var first = await Pay(2500);
        Assert.Equal(201, first.Status);
        Assert.Equal("", Replayed(first));
        var again = await Pay(2500);
        Assert.Equal(201, again.Status);
        Assert.Equal("true", Replayed(again));
        Assert.Equal("/payments/pay_1", first.Header("Location"));
        Assert.Equal("/payments/pay_1", again.Header("Location"));
        Assert.Equal(first.Text, again.Text);
        Assert.Equal(1, gateway.Charges);
    }

    [Fact]
    public async Task TheSameRequestWrittenDifferentlyIsStillTheSameRequest()
    {
        Assert.Equal(201, (await Call("/payments", """{"account": "a", "amountCents": 700}""")).Status);
        var again = await Call("/payments", "{ \"amountCents\":700,\n  \"account\":\"a\" }");
        Assert.Equal((201, "true"), (again.Status, Replayed(again)));
        Assert.Equal(1, gateway.Charges);
    }

    [Fact]
    public async Task TheSameKeyWithADifferentBodyIsA422()
    {
        await Pay(1000);
        Problem(await Pay(9000), 422, "idempotency-key-reused");
        Assert.Equal(1, gateway.Charges);
    }

    [Fact]
    public async Task TheSameKeyOnAnotherOperationIsA422Too()
    {
        var idempotency = new Idempotency(ticker);
        await idempotency.ExecuteAsync("shop", "key", "POST /payments", "body", Replies(201));
        await Assert.ThrowsAsync<KeyReusedException>(
            () => idempotency.ExecuteAsync("shop", "key", "POST /refunds", "body", Replies(201)));
    }

    [Fact]
    public async Task KeysBelongToOneClient()
    {
        var a = await Pay(client: "shop-1");
        var b = await Pay(client: "shop-2");
        Assert.Equal("", Replayed(b));
        Assert.NotEqual((string?)a.Json["id"], (string?)b.Json["id"]);
        Assert.Equal(2, gateway.Charges);
    }

    [Theory]
    [InlineData(null)]
    [InlineData("")]
    [InlineData("  ")]
    public async Task AMissingOrBlankKeyIsA400AndChargesNothing(string? key)
    {
        Problem(await Pay(key: key), 400, "idempotency-key-missing");
        Assert.Equal(0, gateway.Charges);
    }

    [Fact]
    public async Task ADeclineIsAnAnswerTooAndIsReplayedWithoutASecondCharge()
    {
        Problem(await Pay(1013), 402, "card-declined");
        Assert.Equal("true", Replayed(Problem(await Pay(1013), 402, "card-declined")));
        Assert.Equal(1, gateway.Charges);
    }

    [Fact]
    public async Task AfterA503TheSameKeyMayBeRetriedAndChargesOnce()
    {
        gateway.FailNextCharge();
        Assert.NotEqual("", Problem(await Pay(), 503, "gateway-unavailable").Header("Retry-After"));
        var retry = await Pay();
        Assert.Equal((201, ""), (retry.Status, Replayed(retry)));
        Assert.Equal("true", Replayed(await Pay()));
        Assert.Equal(1, gateway.Charges);
    }

    [Fact]
    public async Task AnAnswerOf5xxIsNotRemembered()
    {
        var idempotency = new Idempotency(ticker);
        foreach (var status in new[] { 502, 201 })
        {
            var reply = await idempotency.ExecuteAsync("shop", "key", "POST /x", "body", Replies(status));
            Assert.Equal(status, reply.Status);
        }
    }

    [Fact]
    public async Task KeysAreRememberedFor24HoursAfterTheirFirstUse()
    {
        var first = await Pay();
        ticker.Advance(TimeSpan.FromHours(23));
        Assert.Equal("true", Replayed(await Pay()));
        ticker.Advance(TimeSpan.FromHours(1));
        var later = await Pay();
        Assert.Equal((201, ""), (later.Status, Replayed(later)));
        Assert.NotEqual((string?)first.Json["id"], (string?)later.Json["id"]);
        Assert.Equal(2, gateway.Charges);
    }

    [Fact]
    public async Task RefundsAreIdempotentAsWell()
    {
        const string Refund = """{"paymentId": "pay_42", "amountCents": 500}""";
        Assert.Equal(201, (await Call("/refunds", Refund)).Status);
        Assert.Equal("true", Replayed(await Call("/refunds", Refund)));
        Assert.Equal(1, gateway.Refunds);
    }

    [Fact]
    public async Task TenConcurrentRequestsWithOneKeyChargeExactlyOnce()
    {
        var answers = await Task.WhenAll(Enumerable.Range(0, 10).Select(_ => Task.Run(() => Pay(6100))));
        Assert.Contains(answers, answer => answer.Status == 201);
        Assert.All(answers, answer =>
        {
            Assert.Contains(answer.Status, new[] { 201, 409 });
            Assert.Equal(answer.Status == 409, answer.Header("Retry-After") != "");
        });
        Assert.Equal(1, gateway.Charges);
    }

    [Fact]
    public async Task AKeyInProgressIsRefusedAndOtherKeysDoNotWaitForIt()
    {
        var idempotency = new Idempotency(ticker);
        var reply = await idempotency.ExecuteAsync("shop", "key", "POST /x", "body", async () =>
        {
            await Assert.ThrowsAsync<RequestInProgressException>(
                () => idempotency.ExecuteAsync("shop", "key", "POST /x", "body", Replies(201)));
            return await idempotency.ExecuteAsync("shop", "other", "POST /x", "body", Replies(202));
        });
        Assert.Equal(202, reply.Status);
    }
}

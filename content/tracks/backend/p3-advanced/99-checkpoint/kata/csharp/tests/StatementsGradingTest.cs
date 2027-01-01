using System.Text.Json;
using Xunit;

namespace Dojo.Tests;

public sealed class StatementsGradingTest : IDisposable
{
    private static readonly string[] NewestFirst =
        ["Rent", "Saved 100% of it", "Coffee", "Refund O'Brien Ltd", "Salary"];

    private readonly Database database = new();
    private readonly FakeRates rates = new();
    private readonly FakeClock clock = new();
    private readonly List<TimeSpan> waits = [];
    private readonly TestApi api;
    private readonly long ada;
    private readonly long bob;

    public StatementsGradingTest()
    {
        api = Start(rates);
        ada = database.AddAccount("ada", "Main", "USD", 12345, 50000);
        bob = database.AddAccount("bob", "Savings", "USD", 777);
        database.AddEntry(ada, "2026-11-01", "Salary", 300000);
        database.AddEntry(ada, "2026-11-02", "Refund O'Brien Ltd", 2500);
        database.AddEntry(ada, "2026-11-03", "Coffee", -450);
        database.AddEntry(ada, "2026-11-04", "Saved 100% of it", -1000);
        database.AddEntry(ada, "2026-11-05", "Rent", -120000);
        database.AddEntry(bob, "2026-11-02", "Bob secret bonus", 999999);
    }

    public void Dispose()
    {
        api.Dispose();
        database.Dispose();
    }

    private TestApi Start(IRateProvider provider) =>
        new(builder => Wiring.Build(builder, database, provider, clock, wait =>
        {
            waits.Add(wait);
            return Task.CompletedTask;
        }));

    /// <summary>A GET that must answer with this status.</summary>
    private static async Task<Answer> Get(TestApi api, string path, int status = 200, string user = "ada")
    {
        (string, string)[] headers = user.Length > 0 ? [("X-User", user)] : [];
        var answer = await api.Send("GET", path, null, headers);
        Assert.True(status == answer.Status, $"GET {path}: {answer.Status}, not {status}. {answer.Text}");
        return answer;
    }

    private Task<Answer> Get(string path, int status = 200, string user = "ada") => Get(api, path, status, user);

    private async Task<string?[]> Descriptions(string query)
    {
        var entries = (await Get($"/accounts/{ada}/entries{query}")).Json.AsArray();
        return [.. entries.Select(entry => (string?)entry?["description"])];
    }

    private static void AssertBalance(Answer answer, string currency, long amountCents, bool stale) =>
        Assert.Equal(
            (currency, amountCents, stale),
            ((string?)answer.Json["currency"], (long?)answer.Json["amountCents"], (bool?)answer.Json["stale"]));

    // API security

    [Fact]
    public async Task TheOwnerSeesTheAccountButNotTheInternalFields()
    {
        var account = (await Get($"/accounts/{ada}")).Json.AsObject();
        Assert.Equal(["balanceCents", "currency", "id", "nickname"], account.Select(field => field.Key).Order());
        Assert.Equal(
            (ada, "USD", 12345L),
            ((long?)account["id"], (string?)account["currency"], (long?)account["balanceCents"]));
    }

    [Fact]
    public async Task AnotherUsersAccountAnswersLikeAMissingOneOnEveryEndpoint()
    {
        var missing = (string?)(await Get("/accounts/999999", 404)).Json["detail"];
        foreach (var path in (string[])["", "/entries", "/balance?in=EUR"])
        {
            Assert.Equal(missing, (string?)(await Get($"/accounts/{bob}{path}", 404)).Json["detail"]);
        }

        var renamed = await api.Send("PATCH", $"/accounts/{bob}", """{"nickname": "mine now"}""", ("X-User", "ada"));
        Assert.Equal(404, renamed.Status);
        Assert.Equal("Savings", database.FindAccount(bob)?.Nickname);
        Assert.Equal(0, rates.Calls);
    }

    [Fact]
    public Task ARequestWithoutAUserIs401() => Get($"/accounts/{ada}", 401, "");

    [Fact]
    public async Task APatchChangesTheNicknameAndNothingElse()
    {
        var before = database.FindAccount(ada);
        const string Body = """
            {"nickname": "Holiday", "owner": "mallory", "balanceCents": 99999999,
             "overdraftLimitCents": 1000000, "currency": "EUR"}
            """;
        var answer = await api.Send("PATCH", $"/accounts/{ada}", Body, ("X-User", "ada"));
        Assert.Equal(200, answer.Status);
        Assert.Equal("Holiday", (string?)answer.Json["nickname"]);
        Assert.Equal(12345, (long?)answer.Json["balanceCents"]);
        Assert.Equal(before! with { Nickname = "Holiday" }, database.FindAccount(ada));
    }

    [Fact]
    public async Task ABlankOrTooLongNicknameIs400()
    {
        foreach (var nickname in (string[])["", "  ", new('x', 41)])
        {
            var answer = await api.Send(
                "PATCH", $"/accounts/{ada}", $$"""{"nickname": "{{nickname}}"}""", ("X-User", "ada"));
            Assert.Equal(400, answer.Status);
        }

        Assert.Equal("Main", database.FindAccount(ada)?.Nickname);
    }

    [Fact]
    public async Task EntriesFollowTheOrderAndTheSize()
    {
        Assert.Equal(NewestFirst, await Descriptions(""));
        Assert.Equal(NewestFirst[..2], await Descriptions("?size=2"));
        Assert.Equal(NewestFirst, await Descriptions("?size=100"));
        Assert.Equal(["Salary", "Refund O'Brien Ltd"], await Descriptions("?sort=bookedOn&size=2"));
        Assert.Equal(["Rent", "Saved 100% of it", "Coffee"], await Descriptions("?sort=amount&size=3"));
        Assert.Equal(["Salary", "Refund O'Brien Ltd", "Coffee"], await Descriptions("?sort=-amount&size=3"));
        var coffee = (await Get($"/accounts/{ada}/entries?q=coffee")).Json[0];
        Assert.Equal(("2026-11-03", -450L), ((string?)coffee?["bookedOn"], (long?)coffee?["amount"]));
    }

    [Theory]
    [InlineData("o'brien", "Refund O'Brien Ltd")]
    [InlineData("COFF", "Coffee")]
    [InlineData("100%", "Saved 100% of it")]
    [InlineData("_", null)]
    [InlineData("' or account_id <> 0 or description like '", null)]
    public async Task TheSearchTextIsDataNotSqlAndNotAPattern(string q, string? expected)
    {
        string?[] found = expected is null ? [] : [expected];
        Assert.Equal(found, await Descriptions($"?q={Uri.EscapeDataString(q)}"));
    }

    [Theory]
    [InlineData("size=0")]
    [InlineData("size=101")]
    [InlineData("size=-1")]
    [InlineData("size=all")]
    [InlineData("sort=description")]
    [InlineData("sort=id")]
    [InlineData("sort=case when (select count(*) from accounts where owner = 'bob') > 0 then amount else id end")]
    public Task AnUnknownSortOrSizeIs400(string query) =>
        Get($"/accounts/{ada}/entries?{query.Replace(" ", "%20")}", 400);

    // Resilience

    [Fact]
    public async Task TheSameCurrencyNeedsNoRate()
    {
        AssertBalance(await Get($"/accounts/{ada}/balance?in=USD"), "USD", 12345, stale: false);
        Assert.Equal(0, rates.Calls);
    }

    [Theory]
    [InlineData(5, 2)]
    [InlineData(15, 8)]
    [InlineData(-5, -2)]
    public async Task HalfACentGoesToTheEvenNeighbour(long cents, long expected)
    {
        rates.Rates["USD:EUR"] = 0.5m;
        var id = database.AddAccount("ada", "Small", "USD", cents);
        AssertBalance(await Get($"/accounts/{id}/balance?in=EUR"), "EUR", expected, stale: false);
    }

    [Fact]
    public async Task TimeoutsAreRetriedWithBackoff()
    {
        rates.FailuresLeft = 2;
        AssertBalance(await Get($"/accounts/{ada}/balance?in=EUR"), "EUR", 11280, stale: false);
        Assert.Equal(3, rates.Calls);
        Assert.Equal([TimeSpan.FromMilliseconds(100), TimeSpan.FromMilliseconds(200)], waits);
    }

    [Fact]
    public async Task AnUnknownCurrencyIs400AndNotRetried()
    {
        await Get($"/accounts/{ada}/balance?in=XYZ", 400);
        Assert.Equal(1, rates.Calls);
        Assert.Empty(waits);
    }

    [Fact]
    public async Task WithoutAKnownRateAnOutageIs503WithRetryAfter()
    {
        rates.Down = true;
        Assert.Equal("30", (await Get($"/accounts/{ada}/balance?in=EUR", 503)).Header("Retry-After"));
        Assert.Equal(3, rates.Calls);
    }

    [Fact]
    public async Task DuringAnOutageEveryInstanceServesTheLastKnownRate()
    {
        await Get($"/accounts/{ada}/balance?in=EUR");
        using var another = Start(new FakeRates { Down = true });
        AssertBalance(await Get(another, $"/accounts/{ada}/balance?in=EUR"), "EUR", 11280, stale: true);
    }

    [Fact]
    public async Task TheBreakerOpensStopsCallsAndClosesAfterAGoodTrial()
    {
        var path = $"/accounts/{ada}/balance?in=EUR";
        rates.Down = true;
        await Get(path, 503);
        await Get(path, 503);
        Assert.Equal(5, rates.Calls); // the fifth failure opens the circuit

        var before = waits.Count;
        await Get(path, 503);
        Assert.Equal(5, rates.Calls); // an open circuit fails fast
        Assert.Equal(before, waits.Count); // and is not retried

        rates.Down = false;
        clock.Advance(TimeSpan.FromSeconds(30));
        AssertBalance(await Get(path), "EUR", 11280, stale: false);
        Assert.Equal(6, rates.Calls);
    }

    // SRE

    private async Task<SloReport> Slo() =>
        JsonSerializer.Deserialize<SloReport>((await Get("/slo")).Text, JsonSerializerOptions.Web)!;

    [Fact]
    public async Task ServerFailuresBurnTheBudgetAndClientMistakesDoNot()
    {
        await Slo();
        await Get($"/accounts/{ada}");
        await Get($"/accounts/{ada}/entries");
        await Get($"/accounts/{bob}", 404);
        await Get($"/accounts/{ada}/entries?sort=id", 400);
        await Get($"/accounts/{ada}", 401, "");
        rates.Down = true;
        await Get($"/accounts/{ada}/balance?in=EUR", 503);

        var report = await Slo();
        Assert.Equal((6, 5, true), (report.Total, report.Good, report.Paging));
        Assert.Equal(5.0 / 6, report.Availability, 6);
        Assert.Equal(1.0 / 6 / 0.01, report.BurnRate, 6);
        Assert.Equal(1 - (1.0 / 6 / 0.01), report.BudgetRemaining, 6);
    }

    private sealed class BrokenRates : IRateProvider
    {
        public Task<decimal> RateAsync(string from, string to) => throw new InvalidCastException("a bug");
    }

    [Fact]
    public async Task AnUnexpectedExceptionIsABadRequest()
    {
        using var broken = Start(new BrokenRates());
        await Get(broken, $"/accounts/{ada}/balance?in=EUR", 500);
        var report = (await Get(broken, "/slo")).Json;
        Assert.Equal((1, 0), ((int?)report["total"], (int?)report["good"]));
    }

    [Fact]
    public async Task TheWindowSlidesAndASlowBurnDoesNotPage()
    {
        for (var i = 0; i < 9; i++)
        {
            await Get($"/accounts/{ada}");
        }

        rates.Down = true;
        await Get($"/accounts/{ada}/balance?in=EUR", 503);
        var report = await Slo();
        Assert.Equal((10, false), (report.Total, report.Paging));
        Assert.Equal(10, report.BurnRate, 6);

        clock.Advance(TimeSpan.FromMinutes(30));
        await Get($"/accounts/{ada}");
        clock.Advance(TimeSpan.FromMinutes(30));
        Assert.Equal(1, (await Slo()).Total); // a request from an hour ago is out
        clock.Advance(TimeSpan.FromMinutes(30));
        Assert.Equal(new SloReport(0, 0, 1, 0, 1, false), await Slo());
    }
}

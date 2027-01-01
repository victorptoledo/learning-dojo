using System.Text.Json.Nodes;
using Xunit;

namespace Dojo.Tests;

public sealed class ProblemsGradingTest : IDisposable
{
    private const string Type = "https://api.dojo.example/problems/";

    private readonly TestApi api = new(builder => BankApi.Build(builder, new Bank()));

    public void Dispose() => api.Dispose();

    private Task<Answer> Withdraw(string account, string json) =>
        api.Send("POST", $"/accounts/{account}/withdrawals", json);

    /// <summary>The members of a problem detail, after checking what every problem has.</summary>
    private static JsonNode Problem(Answer answer, int status)
    {
        Assert.Equal(status, answer.Status);
        Assert.StartsWith("application/problem+json", answer.Header("Content-Type"));
        Assert.Equal(status, (int?)answer.Json["status"]);
        Assert.Null(answer.Json["error"]);
        return answer.Json;
    }

    private static void AssertProblem(JsonNode problem, string type, string title, string detail, string instance)
    {
        Assert.Equal(Type + type, (string?)problem["type"]);
        Assert.Equal(title, (string?)problem["title"]);
        Assert.Equal(detail, (string?)problem["detail"]);
        Assert.Equal(instance, (string?)problem["instance"]);
    }

    [Fact]
    public async Task AWithdrawalIs201CreatedWithItsLocation()
    {
        var answer = await Withdraw("acc-1", """{"amountCents": 1500, "reference": "groceries"}""");
        Assert.Equal(201, answer.Status);
        Assert.EndsWith("/accounts/acc-1/withdrawals/1", answer.Header("Location"));
        Assert.Equal(
            """{"id":1,"accountId":"acc-1","amountCents":1500,"reference":"groceries","balanceAfterCents":8500}""",
            answer.Json.ToJsonString());
    }

    [Fact]
    public async Task AnUnknownAccountIsA404ProblemWithEveryMember() => AssertProblem(
        Problem(await api.Send("GET", "/accounts/acc-9"), 404),
        "account-not-found", "Account not found", "account acc-9 does not exist", "/accounts/acc-9");

    [Fact]
    public async Task WithdrawingFromAnUnknownAccountIs404Too() => AssertProblem(
        Problem(await Withdraw("acc-9", """{"amountCents": 100, "reference": "rent"}"""), 404),
        "account-not-found", "Account not found", "account acc-9 does not exist", "/accounts/acc-9/withdrawals");

    [Fact]
    public async Task AFrozenAccountIsA409ConflictProblem() => AssertProblem(
        Problem(await Withdraw("acc-3", """{"amountCents": 100, "reference": "rent"}"""), 409),
        "account-frozen", "Account frozen", "account acc-3 is frozen", "/accounts/acc-3/withdrawals");

    [Fact]
    public async Task InsufficientFundsIsA422ProblemWithExtensionMembers()
    {
        var problem = Problem(await Withdraw("acc-2", """{"amountCents": 900, "reference": "bike"}"""), 422);
        AssertProblem(
            problem, "insufficient-funds", "Insufficient funds", "balance 500 is less than the 900 requested",
            "/accounts/acc-2/withdrawals");
        Assert.Equal((500, 900), ((int?)problem["balance"], (int?)problem["requested"]));
        Assert.Equal(500, (int?)(await api.Send("GET", "/accounts/acc-2")).Json["balanceCents"]);
    }

    [Fact]
    public async Task InvalidFieldsAreA400ProblemWithOneJsonPointerPerError()
    {
        var problem = Problem(await Withdraw("acc-1", """{"amountCents": -5, "reference": ""}"""), 400);
        AssertProblem(
            problem, "validation-error", "Invalid request", "the request has 2 invalid fields",
            "/accounts/acc-1/withdrawals");
        var errors = Assert.IsType<JsonArray>(problem["errors"]);
        Assert.Equal(["#/amountCents", "#/reference"], errors.Select(error => (string?)error?["pointer"]));
        Assert.All(errors, error => Assert.False(string.IsNullOrEmpty((string?)error?["detail"])));
    }

    [Fact]
    public async Task OneInvalidFieldSaysSoInTheSingular()
    {
        var problem = Problem(await Withdraw("acc-1", """{"reference": "no amount"}"""), 400);
        Assert.Equal("the request has 1 invalid field", (string?)problem["detail"]);
        Assert.Equal("#/amountCents", (string?)problem["errors"]?[0]?["pointer"]);
    }

    [Fact]
    public async Task MalformedJsonIsA400Problem() => Problem(await Withdraw("acc-1", "{\"amountCents\": "), 400);

    [Fact]
    public async Task AnUnknownPathIsA404Problem() => Problem(await api.Send("GET", "/no/such/thing"), 404);

    [Fact]
    public async Task ABugIsA500ProblemThatLeaksNothing()
    {
        var answer = await Withdraw("acc-1", """{"amountCents": 666, "reference": "the bug"}""");
        var problem = Problem(answer, 500);
        Assert.Equal("Internal Server Error", (string?)problem["title"]);
        Assert.Equal("an unexpected error occurred", (string?)problem["detail"]);
        Assert.Equal("/accounts/acc-1/withdrawals", (string?)problem["instance"]);
        Assert.DoesNotContain("10.0.3.7", answer.Text);
        Assert.DoesNotContain("Ledger", answer.Text);
        Assert.DoesNotContain("Exception", answer.Text);
    }
}

using Xunit;

namespace Dojo.Tests;

/// <summary>
/// What the mobile app (and every partner integration) relies on: the contract the API had before
/// last month's refactoring. It is a consumer contract: every expectation must pass.
/// </summary>
public sealed class MobileAppContractTest : IDisposable
{
    private readonly InvoiceStore store = new(new Ticker());
    private readonly TestApi api;
    private readonly (string, string) key;

    public MobileAppContractTest()
    {
        var tenants = new Tenants();
        key = ("Authorization", $"Bearer {tenants.Register("mobile")}");
        api = new(builder => BillingApi.Build(builder, tenants, store, new PaymentGateway()));
    }

    public void Dispose() => api.Dispose();

    [Fact]
    public async Task AnInvoiceHasMoneyInCentsADueDayAndAnIssueInstantInUtc()
    {
        var invoice = store.Add("mobile", "Ada Ltd", 12_345, "EUR", new DateOnly(2026, 6, 30));
        var answer = await api.Send("GET", $"/invoices/{invoice.Id}", null, key);
        Assert.Equal(200, answer.Status);
        Assert.Equal(
            $$"""{"id":{{invoice.Id}},"customer":"Ada Ltd","amountCents":12345,"currency":"EUR","status":"OPEN","dueDate":"2026-06-30","issuedAt":"2026-06-01T09:00:00Z"}""",
            answer.Json.ToJsonString());
    }

    [Fact]
    public async Task AnInvoiceIsCreatedWithAnAmountInCents()
    {
        var answer = await api.Send(
            "POST", "/invoices",
            """{"customer": "Grace Ltd", "amountCents": 1990, "currency": "EUR", "dueDate": "2026-07-01"}""", key);
        Assert.Equal(201, answer.Status);
        Assert.NotEqual("", answer.Header("Location"));
        Assert.Equal(1990, (long?)answer.Json["amountCents"]);
        Assert.Equal("2026-07-01", (string?)answer.Json["dueDate"]);
    }

    [Fact]
    public async Task TheListWrapsInvoicesInData()
    {
        store.Add("mobile", "Linus Ltd", 500, "EUR", new DateOnly(2026, 8, 1));
        var invoice = (await api.Send("GET", "/invoices", null, key)).Json["data"]?[0];
        Assert.Equal("Linus Ltd", (string?)invoice?["customer"]);
        Assert.Equal(500, (long?)invoice?["amountCents"]);
    }
}

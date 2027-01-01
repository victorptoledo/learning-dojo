using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using Xunit;

namespace Dojo.Tests;

public sealed class IncidentsGradingTest : IDisposable
{
    private readonly Ticker ticker = new();
    private readonly Tenants tenants = new();
    private readonly PaymentGateway gateway = new();
    private readonly InvoiceStore store;
    private readonly TestApi api;
    private readonly Tenant acme;

    public IncidentsGradingTest()
    {
        store = new(ticker);
        api = new(builder => BillingApi.Build(builder, tenants, store, gateway));
        acme = Register("acme");
    }

    public void Dispose() => api.Dispose();

    private Tenant Register(string id) => new(id, $"Bearer {tenants.Register(id)}", store, api);

    private sealed record Tenant(string Id, string Authorization, InvoiceStore Store, TestApi Api)
    {
        public long Invoice(long cents = 1000) =>
            Store.Add(Id, $"Customer of {Id}", cents, "EUR", new DateOnly(2026, 9, 30)).Id;

        public Task<Answer> Get(string path) => Api.Send("GET", path, null, ("Authorization", Authorization));

        public Task<Answer> Create(string json) => Api.Send("POST", "/invoices", json, ("Authorization", Authorization));

        public Task<Answer> Pay(long invoiceId, long cents = 1000, string? key = "key-1")
        {
            var (path, json) = ($"/invoices/{invoiceId}/payments", $$"""{"amountCents": {{cents}}}""");
            return key is null
                ? Api.Send("POST", path, json, ("Authorization", Authorization))
                : Api.Send("POST", path, json, ("Authorization", Authorization), ("Idempotency-Key", key));
        }
    }

    private static Answer Problem(Answer answer, int status, string type)
    {
        Assert.Equal(status, answer.Status);
        Assert.StartsWith("application/problem+json", answer.Header("Content-Type"));
        Assert.Equal($"https://api.dojo.example/problems/{type}", (string?)answer.Json["type"]);
        Assert.Equal(status, (int?)answer.Json["status"]);
        return answer;
    }

    private static JsonArray Data(Answer answer) =>
        answer.Json["data"] as JsonArray ?? throw new InvalidOperationException($"no data: {answer.Text}");

    private static List<long> Ids(Answer answer) =>
        [.. Data(answer).Select(invoice => (long?)invoice?["id"] ?? throw new InvalidOperationException("no id"))];

    private static List<T> Times<T>(int count, Func<T> make) => [.. Enumerable.Range(0, count).Select(_ => make())];

    // INC-1: the accidental breaking change, and money and time

    [Fact]
    public async Task Inc1AnInvoiceIsBackInTheV1Shape()
    {
        ticker.Advance(new TimeSpan(200, 0, 5, 0)); // winter time in Lisbon
        var id = acme.Invoice(12_345);
        var expected = JsonNode.Parse(
            $$"""
            {
              "id": {{id}}, "customer": "Customer of acme", "amountCents": 12345, "currency": "EUR",
              "status": "OPEN", "dueDate": "2026-09-30", "issuedAt": "2026-12-18T09:05:00Z"
            }
            """);
        var answer = await acme.Get($"/invoices/{id}");
        Assert.True(JsonNode.DeepEquals(expected, answer.Json), answer.Text);
    }

    [Theory]
    [InlineData(1)]
    [InlineData(29)]
    [InlineData(1005)]
    [InlineData(99_999_999_999)]
    public async Task Inc1AmountsInCentsSurviveWithoutRounding(long cents)
    {
        var answer = await acme.Create(
            $$"""{"customer": "Ada Ltd", "amountCents": {{cents}}, "currency": "EUR", "dueDate": "2026-12-31"}""");
        Assert.Equal(201, answer.Status);
        var id = (long?)answer.Json["id"] ?? 0;
        Assert.EndsWith($"/invoices/{id}", answer.Header("Location"));
        Assert.Equal(cents, (long?)answer.Json["amountCents"]);
        Assert.Equal("2026-12-31", (string?)answer.Json["dueDate"]);
        Assert.Equal(cents, store.Find(id)?.AmountCents);
    }

    [Theory]
    [InlineData("""{"customer": "Ada Ltd", "amount": 12.30, "currency": "EUR", "dueDate": "2026-12-31"}""")]
    [InlineData("""{"customer": "Ada Ltd", "amountCents": 12.5, "currency": "EUR", "dueDate": "2026-12-31"}""")]
    [InlineData("""{"customer": "Ada Ltd", "amountCents": 0, "currency": "EUR", "dueDate": "2026-12-31"}""")]
    [InlineData("""{"customer": " ", "amountCents": 1990, "currency": "EUR", "dueDate": "2026-12-31"}""")]
    [InlineData("""{"customer": "Ada Ltd", "amountCents": 1990, "currency": "euro", "dueDate": "2026-12-31"}""")]
    [InlineData("""{"customer": "Ada Ltd", "amountCents": 1990, "currency": "EUR"}""")]
    [InlineData("""{"customer": "Ada Ltd", "amountCents": 1990, "currency": "EUR", "dueDate": "2026-02-30"}""")]
    public async Task Inc1AnInvalidInvoiceIsA400Problem(string json)
    {
        var answer = await acme.Create(json);
        Assert.Equal(400, answer.Status);
        Assert.StartsWith("application/problem+json", answer.Header("Content-Type"));
    }

    [Fact]
    public void Inc1TheSourcesUseExactTypes()
    {
        var root = Environment.GetEnvironmentVariable("DOJO_KATA_DIR") ?? Path.Combine(AppContext.BaseDirectory, "../../..");
        var found = new List<string>();
        foreach (var file in Directory.EnumerateFiles(root, "*.cs"))
        {
            var code = Regex.Replace(
                File.ReadAllText(file), """(?s)/\*.*?\*/|//[^\n]*|"(\\.|[^"\\\n])*"|'(\\.|[^'\\\n])*'""", " ");
            found.AddRange(Regex.Matches(code, @"\b(double|float|Double|Single|DateTime)\b")
                .Select(match => $"{Path.GetFileName(file)}: {match.Value}"));
        }

        Assert.Equal([], found);
    }

    // INC-2: the unbounded list

    [Fact]
    public async Task Inc2TheListHasADefaultPageSizeAndANextLink()
    {
        var ids = Times(120, () => acme.Invoice());
        var first = await acme.Get("/invoices");
        Assert.Equal(ids[..50], Ids(first));
        var cursor = (string?)first.Json["nextCursor"] ?? "";
        Assert.NotEqual("", cursor);
        Assert.DoesNotMatch(@"^\d+$", cursor); // opaque, not a plain id or offset
        var link = Regex.Match(first.Header("Link"), "^<(.*)>; rel=\"next\"$");
        Assert.True(link.Success, $"Link: {first.Header("Link")}");
        Assert.Contains($"cursor={cursor}", link.Groups[1].Value);
        Assert.Equal(ids[50..100], Ids(await acme.Get(link.Groups[1].Value)));
        var everything = await acme.Get("/invoices?limit=200");
        Assert.Equal(120, Data(everything).Count);
        Assert.Null(everything.Json["nextCursor"]);
        Assert.Equal("", everything.Header("Link"));
    }

    [Fact]
    public async Task Inc2ThePageSizeIsBounded()
    {
        foreach (var limit in (int[])[0, 201, 100_000, -5])
        {
            Problem(await acme.Get($"/invoices?limit={limit}"), 400, "invalid-parameter");
        }

        Assert.Equal(200, (await acme.Get("/invoices?limit=1")).Status);
    }

    [Fact]
    public async Task Inc2CursorsWalkEveryInvoiceOnceWhileNewOnesArrive()
    {
        var expected = Times(95, () => acme.Invoice());
        var seen = new List<long>();
        var path = "/invoices?limit=40";
        for (var pages = 0; pages < 20; pages++)
        {
            var page = await acme.Get(path);
            seen.AddRange(Ids(page));
            if ((string?)page.Json["nextCursor"] is not { } cursor)
            {
                break;
            }

            path = $"/invoices?limit=40&cursor={cursor}";
            expected.AddRange(Times(3, () => acme.Invoice()));
        }

        Assert.Equal(expected, seen);
    }

    [Theory]
    [InlineData("not-a-cursor")]
    [InlineData("42")]
    [InlineData("djE6LTU")]
    [InlineData("%C3%A9")]
    public async Task Inc2ACursorFromSomewhereElseIsRefused(string cursor) =>
        Problem(await acme.Get($"/invoices?cursor={cursor}"), 400, "invalid-cursor");

    // INC-3: the leaky 500

    [Fact]
    public async Task Inc3AnUnexpectedErrorIsA500ProblemThatRevealsNothing()
    {
        gateway.BreakNext();
        var answer = Problem(await acme.Pay(acme.Invoice()), 500, "internal-error");
        foreach (var secret in (string[])["connection", "10.0.3.7", "billing_rw", "Exception", "   at ", ".cs"])
        {
            Assert.DoesNotContain(secret, answer.Text);
        }

        Assert.False(string.IsNullOrEmpty((string?)answer.Json["instance"]), "an id that support can find in the logs");
    }

    // INC-4: broken object-level authorisation

    [Fact]
    public async Task Inc4ATenantSeesAndPaysOnlyItsOwnInvoices()
    {
        var other = Register("other");
        var id = acme.Invoice(4200);
        var foreign = Problem(await other.Get($"/invoices/{id}"), 404, "invoice-not-found");
        var missing = Problem(await other.Get("/invoices/999999999"), 404, "invoice-not-found");
        Assert.Equal("Invoice not found", (string?)foreign.Json["title"]);
        Assert.Equal("Invoice not found", (string?)missing.Json["title"]);
        Assert.DoesNotContain("acme", foreign.Text);
        Problem(await other.Pay(id, 4200), 404, "invoice-not-found");
        Assert.Equal(0, gateway.Charges);
        Assert.Equal("OPEN", (string?)(await acme.Get($"/invoices/{id}")).Json["status"]);
        Assert.Empty(Data(await other.Get("/invoices")));
    }

    // INC-5: duplicate charges

    [Fact]
    public async Task Inc5APaymentNeedsAnIdempotencyKey()
    {
        var id = acme.Invoice();
        Problem(await acme.Pay(id, key: null), 400, "idempotency-key-missing");
        Problem(await acme.Pay(id, key: " "), 400, "idempotency-key-missing");
        Assert.Equal(0, gateway.Charges);
    }

    [Fact]
    public async Task Inc5ARetryWithTheSameKeyReplaysThePayment()
    {
        var id = acme.Invoice(2500);
        var first = await acme.Pay(id, 2500);
        Assert.Equal(201, first.Status);
        Assert.NotEqual("", first.Header("Location"));
        Assert.Equal("", first.Header("Idempotent-Replayed"));
        Assert.False(string.IsNullOrEmpty((string?)first.Json["id"]));
        Assert.Equal(id, (long?)first.Json["invoiceId"]);
        Assert.Equal(2500, (long?)first.Json["amountCents"]);
        Assert.Equal("EUR", (string?)first.Json["currency"]);
        Assert.Equal("ch_1", (string?)first.Json["chargeId"]);

        var again = await acme.Pay(id, 2500);
        Assert.Equal(201, again.Status);
        Assert.Equal("true", again.Header("Idempotent-Replayed"));
        Assert.Equal(first.Text, again.Text);
        Assert.Equal(1, gateway.Charges);
        Assert.Equal("PAID", (string?)(await acme.Get($"/invoices/{id}")).Json["status"]);
    }

    [Fact]
    public async Task Inc5APaidInvoiceIsNotChargedAgainAndKeysAreNotReused()
    {
        var (id, another) = (acme.Invoice(3000), acme.Invoice(3000));
        Assert.Equal(201, (await acme.Pay(id, 3000, "used")).Status);
        Problem(await acme.Pay(id, 3000, "new-1"), 409, "invoice-already-paid");
        Problem(await acme.Pay(another, 3000, "used"), 422, "idempotency-key-reused");
        Problem(await acme.Pay(id, 2999, "used"), 422, "idempotency-key-reused");
        Problem(await acme.Pay(another, 2999, "new-2"), 422, "amount-mismatch");
        Assert.Equal(1, gateway.Charges);
    }

    [Fact]
    public async Task Inc5KeysBelongToOneTenant()
    {
        var other = Register("other");
        Assert.Equal(201, (await acme.Pay(acme.Invoice())).Status);
        var theirs = await other.Pay(other.Invoice());
        Assert.Equal(201, theirs.Status);
        Assert.Equal("", theirs.Header("Idempotent-Replayed"));
        Assert.Equal(2, gateway.Charges);
    }

    [Theory]
    [InlineData(new[] { "same", "same", "same", "same" }, new[] { 201, 201, 201, 201 })]
    [InlineData(new[] { "one", "two" }, new[] { 201, 409 })]
    public async Task Inc5OverlappingRequestsChargeAnInvoiceOnce(string[] keys, int[] statuses)
    {
        var id = acme.Invoice();
        var answers = await Task.WhenAll(keys.Select(key => acme.Pay(id, key: key)));
        Assert.Equal(statuses, answers.Select(answer => answer.Status).Order());
        Assert.Equal(1, gateway.Charges);
    }

    // INC-6: the retry storm

    [Fact]
    public async Task Inc6AnOutageIsA503WithRetryAfterAndTheKeyStaysUsable()
    {
        var id = acme.Invoice();
        gateway.FailNext();
        var down = Problem(await acme.Pay(id), 503, "payment-provider-unavailable");
        Assert.Equal("30", down.Header("Retry-After"));
        Assert.Equal("OPEN", (string?)(await acme.Get($"/invoices/{id}")).Json["status"]);
        var retry = await acme.Pay(id);
        Assert.Equal(201, retry.Status);
        Assert.Equal("", retry.Header("Idempotent-Replayed"));
        Assert.Equal(1, gateway.Charges);
    }

    [Fact]
    public async Task Inc6AfterA500TheKeyStaysUsableToo()
    {
        var id = acme.Invoice();
        gateway.BreakNext();
        Assert.Equal(500, (await acme.Pay(id)).Status);
        Assert.Equal(201, (await acme.Pay(id)).Status);
    }

    [Fact]
    public async Task AuthenticationStillWorks()
    {
        var answer = Problem(await api.Send("GET", "/invoices"), 401, "unauthorized");
        Assert.StartsWith("Bearer", answer.Header("WWW-Authenticate"));
    }
}

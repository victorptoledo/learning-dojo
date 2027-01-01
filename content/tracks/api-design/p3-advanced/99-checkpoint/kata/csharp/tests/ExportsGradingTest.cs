using System.Globalization;
using System.Security.Cryptography;
using System.Text.Json.Nodes;
using System.Text;
using Xunit;

namespace Dojo.Tests;

public sealed class ExportsGradingTest : IDisposable
{
    private const string Orders = """{"dataset": "orders", "format": "csv"}""";
    private const string Invoices = """{"dataset": "invoices", "format": "ndjson"}""";
    private const string Missing = "/exports/exp_0";

    private readonly Ticker ticker = new();
    private readonly Partners partners = new();
    private readonly Exporter exporter = new();
    private readonly WebhookSender sender = new();
    private readonly BackgroundJobs jobs;
    private readonly TestApi api;
    private readonly Client acme;

    public ExportsGradingTest()
    {
        jobs = new(ticker);
        api = new(builder => ExportsApi.Build(builder, partners, exporter, jobs, sender, ticker));
        acme = Register("acme-test", "exports:read", "exports:write");
    }

    public void Dispose() => api.Dispose();

    private Client Register(string id, params string[] scopes) => new(id, partners.Register(id, scopes), api, sender);

    private async Task After(TimeSpan duration)
    {
        ticker.Advance(duration);
        await jobs.RunDueAsync();
    }

    private sealed record Client(string Id, Credentials Credentials, TestApi Api, WebhookSender Sender)
    {
        private readonly (string, string) authorization = ("Authorization", $"Bearer {Credentials.ApiKey}");

        public IReadOnlyList<Delivery> Deliveries => Sender.DeliveriesTo(Id);

        public Task<Answer> Get(string path) => Api.Send("GET", path, null, authorization);

        public Task<Answer> Post(string json = Orders) => Api.Send("POST", "/exports", json, authorization);

        public async Task<string> Started(string json = Orders)
        {
            var answer = await Post(json);
            Assert.Equal(202, answer.Status);
            return (string?)answer.Json["id"] ?? "";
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

    private static void AssertJson(string expected, JsonNode? actual) =>
        Assert.True(JsonNode.DeepEquals(JsonNode.Parse(expected), actual), $"expected {expected}, got {actual?.ToJsonString()}");

    // Who is calling

    [Fact]
    public async Task AKeyInTheQueryStringIsRefusedEvenAValidOne()
    {
        var key = acme.Credentials.ApiKey;
        Problem(await api.Send("POST", $"/exports?apiKey={key}", Orders), 400, "key-in-query");
        Problem(await acme.Get($"/exports/exp_1?apiKey={key}"), 400, "key-in-query");
    }

    [Theory]
    [InlineData("")]
    [InlineData("Basic YWRtaW46YWRtaW4=")]
    [InlineData("Bearer dk_test_not_a_key")]
    public async Task AMissingMalformedOrUnknownKeyIs401WithABearerChallenge(string authorization)
    {
        foreach (var answer in (Answer[])
            [
                await api.Send("GET", "/exports/exp_1", null, ("Authorization", authorization)),
                await api.Send("POST", "/exports", Orders, ("Authorization", authorization)),
            ])
        {
            Problem(answer, 401, "unauthorized");
            Assert.Equal("Bearer error=\"invalid_token\"", answer.Header("WWW-Authenticate"));
            Assert.Equal("", answer.Header("RateLimit"));
        }
    }

    [Fact]
    public async Task AKeyWithoutTheScopeIs403NamingTheScope()
    {
        var writing = Problem(await Register("reader", "exports:read").Post(), 403, "insufficient-scope");
        Assert.Equal("Bearer error=\"insufficient_scope\", scope=\"exports:write\"", writing.Header("WWW-Authenticate"));
        var reading = Problem(await Register("writer", "exports:write").Get("/exports/exp_1"), 403, "insufficient-scope");
        Assert.Contains("scope=\"exports:read\"", reading.Header("WWW-Authenticate"));
    }

    // Long-running operations

    [Fact]
    public async Task AnExportIsAcceptedAtOnceAndRunsInTheBackground()
    {
        var accepted = await acme.Post();
        Assert.Equal(202, accepted.Status);
        var id = (string?)accepted.Json["id"];
        var running = $$"""{"id": "{{id}}", "dataset": "orders", "format": "csv", "status": "RUNNING"}""";
        AssertJson(running, accepted.Json);
        Assert.EndsWith($"/exports/{id}", accepted.Header("Location"));
        Assert.Equal("5", accepted.Header("Retry-After"));
        Assert.Equal(0, exporter.Runs); // the export must not run inside the request

        var polled = await acme.Get($"/exports/{id}");
        Assert.Equal(200, polled.Status);
        AssertJson(running, polled.Json);
        Assert.Equal("5", polled.Header("Retry-After"));

        await jobs.RunDueAsync();
        Assert.Equal(1, exporter.Runs);
        var done = await acme.Get($"/exports/{id}");
        AssertJson(
            $$"""
            {
              "id": "{{id}}", "dataset": "orders", "format": "csv", "status": "SUCCEEDED",
              "resultUrl": "https://files.dojo.example/exports/{{id}}.csv"
            }
            """,
            done.Json);
        Assert.Equal("", done.Header("Retry-After"));
    }

    [Fact]
    public async Task AFailedExportSaysWhyAsAProblem()
    {
        var id = await acme.Started(Invoices);
        await jobs.RunDueAsync();
        var answer = await acme.Get($"/exports/{id}");
        Assert.Equal(200, answer.Status);
        AssertJson(
            $$"""
            {
              "id": "{{id}}", "dataset": "invoices", "format": "ndjson", "status": "FAILED",
              "error": {
                "type": "https://api.dojo.example/problems/export-failed",
                "title": "Export failed",
                "detail": "the invoices warehouse is offline"
              }
            }
            """,
            answer.Json);
    }

    [Theory]
    [InlineData("""{"dataset": "orders", "format": "xlsx"}""")]
    [InlineData("""{"dataset": "users", "format": "csv"}""")]
    [InlineData("""{"dataset": "orders"}""")]
    [InlineData("not json")]
    public async Task AnInvalidRequestIsA400ProblemAndStartsNothing(string json)
    {
        var answer = await acme.Post(json);
        Assert.Equal(400, answer.Status);
        Assert.StartsWith("application/problem+json", answer.Header("Content-Type"));
        Assert.Equal("\"default\";r=9;t=1", answer.Header("RateLimit"));
        await jobs.RunDueAsync();
        Assert.Equal(0, exporter.Runs);
        Assert.Empty(acme.Deliveries);
    }

    [Fact]
    public async Task AnotherPartnersExportIsAsUnknownAsAMissingOne()
    {
        var other = Register("other", "exports:read");
        var path = $"/exports/{await acme.Started()}";
        foreach (var answer in (Answer[])[await other.Get(path), await other.Get("/exports/exp_999999")])
        {
            Problem(answer, 404, "export-not-found");
            Assert.Equal("Export not found", (string?)answer.Json["title"]);
            Assert.Null(answer.Json["dataset"]);
        }

        Assert.Equal(200, (await acme.Get(path)).Status);
    }

    // Rate limiting

    private static string Budget(Answer answer)
    {
        Assert.Equal("\"default\";q=10;w=10", answer.Header("RateLimit-Policy"));
        return answer.Header("RateLimit");
    }

    [Fact]
    public async Task EveryAnswerTellsTheClientItsBudgetAndABurstEndsIn429()
    {
        for (var used = 1; used <= 10; used++)
        {
            var answer = Problem(await acme.Get(Missing), 404, "export-not-found");
            Assert.Equal($"\"default\";r={10 - used};t={used}", Budget(answer));
        }

        var refused = Problem(await acme.Get(Missing), 429, "rate-limited");
        Assert.Equal("1", refused.Header("Retry-After"));
        Assert.Equal("\"default\";r=0;t=10", Budget(refused));

        ticker.Advance(TimeSpan.FromSeconds(1));
        Assert.Equal("\"default\";r=0;t=10", Budget(Problem(await acme.Get(Missing), 404, "export-not-found")));
        Problem(await acme.Get(Missing), 429, "rate-limited");

        ticker.Advance(TimeSpan.FromMilliseconds(3500));
        Assert.Equal("\"default\";r=2;t=8", Budget(await acme.Get(Missing)));
    }

    [Fact]
    public async Task TheRetryAfterOfA429IsTheTimeUntilTheNextToken()
    {
        for (var i = 0; i < 10; i++)
        {
            await acme.Get(Missing);
        }

        ticker.Advance(TimeSpan.FromMilliseconds(200));
        Assert.Equal("1", Problem(await acme.Get(Missing), 429, "rate-limited").Header("Retry-After"));
        ticker.Advance(TimeSpan.FromSeconds(10));
        Assert.Equal("\"default\";r=9;t=1", Budget(await acme.Get(Missing)));
    }

    [Fact]
    public async Task EachPartnerHasItsOwnBucketAndItIsCheckedBeforeTheScope()
    {
        var busy = Register("busy", "exports:read");
        for (var i = 0; i < 10; i++)
        {
            await busy.Get(Missing);
        }

        Problem(await busy.Get(Missing), 429, "rate-limited");
        Problem(await busy.Post(), 429, "rate-limited");
        var fresh = Register("fresh", "exports:read");
        Assert.Equal("\"default\";r=9;t=1", Budget(Problem(await fresh.Post(), 403, "insufficient-scope")));
        Assert.Equal("\"default\";r=8;t=2", Budget(await fresh.Get(Missing)));
    }

    // Webhooks

    /// <summary>The event of a delivery, after checking its headers and its signature.</summary>
    private static JsonNode EventOf(Client partner, Delivery delivery)
    {
        var json = JsonNode.Parse(delivery.Body)!;
        var id = delivery.Headers["webhook-id"];
        Assert.StartsWith("application/json", delivery.Headers["content-type"]);
        Assert.NotEqual("", id);
        Assert.Equal(id, (string?)json["id"]);
        var key = Convert.FromBase64String(partner.Credentials.WebhookSecret["whsec_".Length..]);
        var content = Encoding.UTF8.GetBytes($"{id}.{delivery.Headers["webhook-timestamp"]}.{delivery.Body}");
        var signature = Convert.ToBase64String(HMACSHA256.HashData(key, content));
        Assert.Equal($"v1,{signature}", delivery.Headers["webhook-signature"]);
        return json;
    }

    [Fact]
    public async Task AFinishedExportIsAnnouncedByASignedWebhook()
    {
        var id = await acme.Started();
        Assert.Empty(acme.Deliveries); // nothing is sent before the export finishes
        await After(TimeSpan.FromSeconds(90));
        var delivery = Assert.Single(acme.Deliveries);
        var json = EventOf(acme, delivery);
        Assert.Equal($"{ticker.Now.ToUnixTimeSeconds()}", delivery.Headers["webhook-timestamp"]);
        Assert.Equal("export.succeeded", (string?)json["type"]);
        var createdAt = (string?)json["createdAt"] ?? "";
        Assert.EndsWith("Z", createdAt);
        Assert.Equal(ticker.Now, DateTimeOffset.Parse(createdAt, CultureInfo.InvariantCulture));
        var url = $"https://files.dojo.example/exports/{id}.csv";
        AssertJson($$"""{"exportId": "{{id}}", "status": "SUCCEEDED", "resultUrl": "{{url}}"}""", json["data"]);
    }

    [Fact]
    public async Task AFailedExportIsAnnouncedToo()
    {
        var id = await acme.Started(Invoices);
        await jobs.RunDueAsync();
        var json = EventOf(acme, Assert.Single(acme.Deliveries));
        Assert.Equal("export.failed", (string?)json["type"]);
        Assert.Equal(id, (string?)json["data"]?["exportId"]);
        Assert.Equal("FAILED", (string?)json["data"]?["status"]);
    }

    [Fact]
    public async Task EveryEventHasItsOwnId()
    {
        await acme.Started();
        await acme.Started("""{"dataset": "customers", "format": "ndjson"}""");
        await jobs.RunDueAsync();
        Assert.Equal(2, acme.Deliveries.Count);
        Assert.Equal(2, acme.Deliveries.Select(delivery => (string?)EventOf(acme, delivery)["id"]).Distinct().Count());
    }

    [Fact]
    public async Task AFailedDeliveryIsRetriedAfter10Then20SecondsWithTheSameId()
    {
        sender.FailNext(acme.Id, 2);
        await acme.Started();
        var start = ticker.Now.ToUnixTimeSeconds();
        await jobs.RunDueAsync();
        foreach (var (wait, count) in ((int, int)[])[(9, 1), (1, 2), (19, 2), (1, 3), (3600, 3)])
        {
            await After(TimeSpan.FromSeconds(wait));
            Assert.Equal(count, acme.Deliveries.Count);
        }

        Assert.Single(acme.Deliveries.Select(delivery => delivery.Body).Distinct());
        Assert.All(acme.Deliveries, delivery => EventOf(acme, delivery));
        Assert.Equal(
            [$"{start}", $"{start + 10}", $"{start + 30}"],
            acme.Deliveries.Select(delivery => delivery.Headers["webhook-timestamp"]));
    }

    [Fact]
    public async Task DeliveryGivesUpAfterFiveAttempts()
    {
        sender.FailNext(acme.Id, 1000);
        await acme.Started();
        await jobs.RunDueAsync();
        foreach (var (wait, count) in ((int, int)[])[(10, 2), (20, 3), (40, 4), (80, 5), (21_600, 5)])
        {
            await After(TimeSpan.FromSeconds(wait));
            Assert.Equal(count, acme.Deliveries.Count);
        }
    }
}

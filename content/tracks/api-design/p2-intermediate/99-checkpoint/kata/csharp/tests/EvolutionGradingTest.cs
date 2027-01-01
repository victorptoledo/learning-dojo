using System.Text.Json.Nodes;
using Xunit;

namespace Dojo.Tests;

public sealed class EvolutionGradingTest : IDisposable
{
    private const string Hedy =
        """{"givenName": "Hedy", "familyName": "Lamarr", "emails": ["hedy@example.com"], "country": "AT"}""";

    private readonly TestApi api = new(builder => CustomersApi.Build(builder, new CustomerStore()));

    public void Dispose() => api.Dispose();

    private Task<Answer> Get(string path) => api.Send("GET", path);

    private static void AssertProblem(Answer answer, int status)
    {
        Assert.Equal(status, answer.Status);
        Assert.StartsWith("application/problem+json", answer.Header("Content-Type"));
    }

    private static void AssertJson(string expected, JsonNode actual) =>
        Assert.True(JsonNode.DeepEquals(JsonNode.Parse(expected), actual), $"expected {expected}, but got {actual.ToJsonString()}");

    // The old client keeps working (the same contract as LegacyClientContractTest).

    [Fact]
    public async Task V1ReadsKeepTheirShape()
    {
        AssertJson(
            """
            {"id": 1, "name": "Ada Lovelace", "email": "ada@example.com", "phone": "+44 20 7946 0001",
             "status": "ACTIVE"}
            """,
            (await Get("/customers/1")).Json);
        AssertJson(
            """
            {"id": 2, "name": "Linus Torvalds", "email": "linus@example.org", "phone": "+358 9 0000 0002",
             "status": "INACTIVE"}
            """,
            (await Get("/customers/2")).Json);
        Assert.Equal("INACTIVE", (string?)(await Get("/customers/3")).Json["status"]);
    }

    [Fact]
    public async Task V1SignupsKeepWorkingAndIgnoreFieldsTheyDoNotKnow()
    {
        var answer = await api.Send(
            "POST", "/customers", """{"name": "Alan Turing", "email": "alan@example.com", "nickname": "Prof"}""");
        Assert.Equal(201, answer.Status);
        Assert.EndsWith("/customers/4", answer.Header("Location"));
        AssertJson(
            """{"id": 4, "name": "Alan Turing", "email": "alan@example.com", "phone": null, "status": "ACTIVE"}""",
            answer.Json);
        AssertProblem(await Get("/customers/424242"), 404);
    }

    [Theory]
    [InlineData("""{"name": "", "email": "a@example.com"}""")]
    [InlineData("""{"name": "A", "email": "not-an-email"}""")]
    [InlineData("""{"name": "A"}""")]
    public async Task V1SignupsAreStillValidated(string signup) =>
        AssertProblem(await api.Send("POST", "/customers", signup), 400);

    [Fact]
    public async Task ANameWithoutASpaceHasAnEmptyFamilyName()
    {
        var answer = await api.Send("POST", "/customers", """{"name": "Plato", "email": "p@example.com"}""");
        Assert.Equal("Plato", (string?)answer.Json["name"]);
        var plato = (await Get("/v2/customers/4")).Json;
        Assert.Equal(("Plato", ""), ((string?)plato["givenName"], (string?)plato["familyName"]));
    }

    // Version 1 announces its end.

    [Fact]
    public async Task V1AnswersAreDeprecatedWithASunsetAndASuccessor()
    {
        var read = await Get("/customers/1");
        var signup = await api.Send("POST", "/customers", """{"name": "Kay", "email": "kay@example.com"}""");
        foreach (var (answer, id) in new[] { (read, 1), (signup, 4) })
        {
            Assert.Equal("@1793491200", answer.Header("Deprecation"));
            Assert.Equal("Tue, 01 Jun 2027 00:00:00 GMT", answer.Header("Sunset"));
            Assert.Contains($"</v2/customers/{id}>; rel=\"successor-version\"", answer.Header("Link"));
            Assert.Contains(
                "<https://api.dojo.example/docs/migrate-to-v2>; rel=\"deprecation\"", answer.Header("Link"));
        }
    }

    [Fact]
    public async Task V2IsNotDeprecated()
    {
        var answer = await Get("/v2/customers/1");
        Assert.Equal(200, answer.Status);
        Assert.Equal(("", ""), (answer.Header("Deprecation"), answer.Header("Sunset")));
    }

    // Version 2.

    [Fact]
    public async Task V2ServesTheNewModel()
    {
        AssertJson(
            """
            {"id": 2, "givenName": "Linus", "familyName": "Torvalds",
             "emails": ["linus@example.org", "lt@example.com"], "phoneNumber": "+358 9 0000 0002",
             "status": "INACTIVE", "country": "FI"}
            """,
            (await Get("/v2/customers/2")).Json);
        Assert.Equal("SUSPENDED", (string?)(await Get("/v2/customers/3")).Json["status"]);
        AssertProblem(await Get("/v2/customers/424242"), 404);
    }

    [Fact]
    public async Task V2SignupsUseTheNewShape()
    {
        var answer = await api.Send("POST", "/v2/customers", Hedy);
        Assert.Equal(201, answer.Status);
        Assert.EndsWith("/v2/customers/4", answer.Header("Location"));
        AssertJson(
            """
            {"id": 4, "givenName": "Hedy", "familyName": "Lamarr", "emails": ["hedy@example.com"],
             "phoneNumber": null, "status": "ACTIVE", "country": "AT"}
            """,
            answer.Json);
    }

    [Theory]
    [InlineData("country", "null")]
    [InlineData("country", "\"at\"")]
    [InlineData("country", "\"AUT\"")]
    [InlineData("emails", "[]")]
    [InlineData("emails", "null")]
    [InlineData("emails", "[\"hedy@example.com\", \"nope\"]")]
    [InlineData("givenName", "\" \"")]
    [InlineData("familyName", "null")]
    public async Task V2SignupsAreValidated(string field, string wrong)
    {
        var signup = JsonNode.Parse(Hedy)!.AsObject();
        signup[field] = JsonNode.Parse(wrong);
        AssertProblem(await api.Send("POST", "/v2/customers", signup.ToJsonString()), 400);
    }

    [Fact]
    public async Task OneCustomerTwoRepresentations()
    {
        var margaret = await api.Send(
            "POST", "/v2/customers",
            """
            {"givenName": "Margaret", "familyName": "Hamilton", "country": "US",
             "emails": ["margaret@example.com", "mh@example.org"]}
            """);
        Assert.Equal(201, margaret.Status);
        var old = (await Get("/customers/4")).Json;
        Assert.Equal(("Margaret Hamilton", "margaret@example.com"), ((string?)old["name"], (string?)old["email"]));

        var barbara = await api.Send(
            "POST", "/customers", """{"name": "Barbara Liskov", "email": "b@example.com", "phone": "+1 617"}""");
        Assert.Equal(201, barbara.Status);
        AssertJson(
            """
            {"id": 5, "givenName": "Barbara", "familyName": "Liskov", "emails": ["b@example.com"],
             "phoneNumber": "+1 617", "status": "ACTIVE", "country": null}
            """,
            (await Get("/v2/customers/5")).Json);
    }

    [Theory]
    [InlineData("/customers/1", "/customers/1", 304)]
    [InlineData("/v2/customers/1", "/v2/customers/1", 304)]
    [InlineData("/customers/1", "/v2/customers/1", 200)]
    [InlineData("/v2/customers/1", "/customers/1", 200)]
    public async Task EachRepresentationHasItsOwnETag(string from, string to, int status)
    {
        var etag = (await Get(from)).Header("ETag");
        Assert.NotEqual("", etag);
        Assert.Equal(status, (await api.Send("GET", to, null, ("If-None-Match", etag))).Status);
    }

    [Fact]
    public async Task SignupsHaveAnETagToo() =>
        Assert.NotEqual("", (await api.Send("POST", "/v2/customers", Hedy)).Header("ETag"));
}

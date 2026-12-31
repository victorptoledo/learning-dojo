using Microsoft.AspNetCore.WebUtilities;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using Xunit;

namespace Dojo.Tests;

public sealed class OrdersGradingTest : IDisposable
{
    private readonly TestApi api = new(builder => OrdersApi.Build(builder, new OrderStore()));

    public void Dispose() => api.Dispose();

    private async Task<JsonNode> Page(string query)
    {
        var answer = await api.Send("GET", $"/orders?{query}");
        Assert.Equal(200, answer.Status);
        return answer.Json;
    }

    private static IEnumerable<int?> Ids(JsonNode page) => Items(page).Select(order => (int?)order?["id"]);

    private static JsonArray Items(JsonNode page) => Assert.IsType<JsonArray>(page["items"]);

    private static JsonNode Problem(Answer answer, int status, string type)
    {
        Assert.Equal(status, answer.Status);
        Assert.StartsWith("application/problem+json", answer.Header("Content-Type"));
        Assert.Equal(status, (int?)answer.Json["status"]);
        Assert.Equal($"https://api.dojo.example/problems/{type}", (string?)answer.Json["type"]);
        return answer.Json;
    }

    /// <summary>From each rel to the query parameters of its URL, as sorted text.</summary>
    private async Task<Dictionary<string, string>> Links(string query)
    {
        var header = (await api.Send("GET", $"/orders?{query}")).Header("Link");
        return Regex.Matches(header, "<([^>]+)>;\\s*rel=\"(\\w+)\"").ToDictionary(
            link => link.Groups[2].Value,
            link => string.Join("&", QueryHelpers.ParseQuery(new Uri(link.Groups[1].Value).Query)
                .Select(parameter => $"{parameter.Key}={parameter.Value}").Order(StringComparer.Ordinal)));
    }

    [Fact]
    public async Task TheDefaultPageIsPage1Of10ByIdWithTotals()
    {
        var page = await Page("");
        Assert.Equal([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], Ids(page));
        Assert.Equal(
            (1, 10, 30, 3),
            ((int?)page["page"], (int?)page["size"], (int?)page["totalItems"], (int?)page["totalPages"]));
    }

    [Fact]
    public async Task TheCollectionIsFilteredByStatusAndCustomer()
    {
        var shipped = await Page("status=SHIPPED");
        Assert.All(Items(shipped), order => Assert.Equal("SHIPPED", (string?)order?["status"]));
        Assert.Equal((8, 1), ((int?)shipped["totalItems"], (int?)shipped["totalPages"]));
        Assert.Equal([6, 18, 30], Ids(await Page("status=SHIPPED&customer=cust-1")));
        Assert.Empty(Ids(await Page("customer=nobody")));
    }

    [Theory]
    [InlineData("sort=-createdAt&size=3", 2, 10, 18)]
    [InlineData("sort=-createdAt&size=3&page=2", 26, 6, 14)]
    [InlineData("sort=-createdAt&size=3&page=3", 22, 30)]
    [InlineData("sort=totalCents,-id", 30, 10, 26, 6, 22, 2, 18, 14)]
    [InlineData("sort=-totalCents", 14, 18, 2, 22, 6, 26, 10, 30)]
    public async Task SortsByEveryKeyThenById(string query, params int[] ids) =>
        Assert.Equal(ids.Select(id => (int?)id), Ids(await Page($"status=SHIPPED&{query}")));

    [Fact]
    public async Task APagePastTheEndIsAnEmptyPageNotAnError()
    {
        var page = await Page("status=SHIPPED&size=5&page=7");
        Assert.Empty(Items(page));
        Assert.Equal((7, 8, 2), ((int?)page["page"], (int?)page["totalItems"], (int?)page["totalPages"]));
    }

    [Fact]
    public async Task TheLinksPointToTheNeighboursAndKeepTheFilters()
    {
        var links = await Links("status=PAID&size=3&page=2");
        Assert.Equal(4, links.Count);
        Assert.Equal("page=1&size=3&status=PAID", links["first"]);
        Assert.Equal("page=1&size=3&status=PAID", links["prev"]);
        Assert.Equal("page=3&size=3&status=PAID", links["next"]);
        Assert.Equal("page=3&size=3&status=PAID", links["last"]);
    }

    [Fact]
    public async Task TheLastPageHasNoNextLinkAndTheFirstNoPrev()
    {
        Assert.Equal(["first", "last", "prev"], (await Links("status=PAID&size=3&page=3")).Keys.Order());
        var first = await Links("status=PAID&size=3");
        Assert.Equal(["first", "last", "next"], first.Keys.Order());
        Assert.Equal("page=2&size=3&status=PAID", first["next"]);
    }

    [Theory]
    [InlineData("sort=price", "sort")]
    [InlineData("sort=-secret", "sort")]
    [InlineData("size=101", "size")]
    [InlineData("size=0", "size")]
    [InlineData("page=0", "page")]
    [InlineData("status=LOST", "status")]
    public async Task BadQueryParametersAre400ProblemsNamingTheParameter(string query, string parameter)
    {
        var problem = Problem(await api.Send("GET", $"/orders?{query}"), 400, "invalid-parameter");
        Assert.Equal("Invalid query parameter", (string?)problem["title"]);
        Assert.Equal(parameter, (string?)problem["parameter"]);
    }

    [Fact]
    public async Task APageThatIsNotANumberIs400() =>
        Assert.Equal(400, (await api.Send("GET", "/orders?page=two")).Status);

    [Fact]
    public async Task OneOrderAndAMissingOne()
    {
        var order = (await api.Send("GET", "/orders/7")).Json;
        Assert.Equal((7, "cust-2", 2000), ((int?)order["id"], (string?)order["customer"], (int?)order["totalCents"]));
        var problem = Problem(await api.Send("GET", "/orders/999999"), 404, "order-not-found");
        Assert.Equal("Order not found", (string?)problem["title"]);
        Assert.Equal("order 999999 does not exist", (string?)problem["detail"]);
        Assert.Equal("/orders/999999", (string?)problem["instance"]);
    }

    [Fact]
    public async Task PlacingAnOrderIs201WithLocation()
    {
        var placed = await api.Send("POST", "/orders", """{"customer": "cust-9", "totalCents": 4200}""");
        Assert.Equal(201, placed.Status);
        Assert.EndsWith("/orders/31", placed.Header("Location"));
        Assert.Equal("PENDING", (string?)placed.Json["status"]);
        Assert.Equal("cust-9", (string?)(await api.Send("GET", "/orders/31")).Json["customer"]);
    }

    [Fact]
    public async Task AnInvalidOrderIsA400ValidationProblem()
    {
        var answer = await api.Send("POST", "/orders", """{"customer": " ", "totalCents": 0}""");
        var problem = Problem(answer, 400, "validation-error");
        Assert.Equal("Invalid request", (string?)problem["title"]);
        Assert.Equal("the request has 2 invalid fields", (string?)problem["detail"]);
        var pointers = problem["errors"]?.AsArray().Select(error => (string?)error?["pointer"]);
        Assert.Equal(["#/customer", "#/totalCents"], pointers);
    }

    [Fact]
    public async Task CancellingIsAStateChangeOnItsOwnResourceAndCanBeRepeated()
    {
        for (var i = 0; i < 2; i++)
        {
            var answer = await api.Send("POST", "/orders/1/cancellation");
            Assert.Equal(200, answer.Status);
            Assert.Equal("CANCELLED", (string?)answer.Json["status"]);
        }

        Assert.Equal("CANCELLED", (string?)(await api.Send("GET", "/orders/1")).Json["status"]);
    }

    [Fact]
    public async Task AShippedOrderCannotBeCancelled()
    {
        var problem = Problem(await api.Send("POST", "/orders/2/cancellation"), 409, "order-not-cancellable");
        Assert.Equal("Order cannot be cancelled", (string?)problem["title"]);
        Assert.Equal("order 2 is SHIPPED and can no longer be cancelled", (string?)problem["detail"]);
        Assert.Equal("SHIPPED", (string?)(await api.Send("GET", "/orders/2")).Json["status"]);
    }
}

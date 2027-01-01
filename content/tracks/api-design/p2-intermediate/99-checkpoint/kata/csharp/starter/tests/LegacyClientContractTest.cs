using Xunit;

namespace Dojo.Tests;

/// <summary>
/// What the mobile app (still on the first version of the API) relies on. It is a consumer contract:
/// every expectation here must keep passing, whatever the server becomes.
/// </summary>
public sealed class LegacyClientContractTest : IDisposable
{
    private readonly TestApi api = new(builder => CustomersApi.Build(builder, new CustomerStore()));

    public void Dispose() => api.Dispose();

    [Fact]
    public async Task ReadsACustomerWithNameEmailPhoneAndStatus()
    {
        var answer = await api.Send("GET", "/customers/1");
        Assert.Equal(200, answer.Status);
        Assert.Equal(1, (int?)answer.Json["id"]);
        Assert.Equal("Ada Lovelace", (string?)answer.Json["name"]);
        Assert.Equal("ada@example.com", (string?)answer.Json["email"]);
        Assert.Equal("+44 20 7946 0001", (string?)answer.Json["phone"]);
        Assert.Equal("ACTIVE", (string?)answer.Json["status"]);
    }

    [Fact]
    public async Task TheEmailIsThePrimaryOne() =>
        Assert.Equal("linus@example.org", (string?)(await api.Send("GET", "/customers/2")).Json["email"]);

    [Fact]
    public async Task TheStatusIsOneOfTheTwoValuesTheAppKnows() =>
        Assert.Equal("INACTIVE", (string?)(await api.Send("GET", "/customers/3")).Json["status"]);

    [Fact]
    public async Task SignsUpACustomerWithNameEmailAndPhone()
    {
        var answer = await api.Send(
            "POST", "/customers", """{"name": "Alan Turing", "email": "alan@example.com", "phone": "+44 161"}""");
        Assert.Equal(201, answer.Status);
        Assert.Contains("/customers/", answer.Header("Location"));
        Assert.Equal("Alan Turing", (string?)answer.Json["name"]);
        Assert.Equal("alan@example.com", (string?)answer.Json["email"]);
        Assert.Equal("ACTIVE", (string?)answer.Json["status"]);
    }

    [Fact]
    public async Task AMissingCustomerIs404() =>
        Assert.Equal(404, (await api.Send("GET", "/customers/424242")).Status);
}

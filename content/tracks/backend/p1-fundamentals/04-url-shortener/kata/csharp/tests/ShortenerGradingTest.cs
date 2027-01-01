using System.Text.Json;
using Xunit;

namespace Dojo.Tests;

public sealed class ShortenerGradingTest : IDisposable
{
    private readonly TestApi api = new(builder => LinksApi.Build(builder, new Shortener()));

    public void Dispose() => api.Dispose();

    private Task<Answer> Get(string path) => api.Send("GET", path);

    private Task<Answer> Shorten(string? url, string? code = null) =>
        api.Send("POST", "/links", JsonSerializer.Serialize(new { url, code }));

    [Fact]
    public async Task ACustomCodeRedirectsWith302ToTheTarget()
    {
        var created = await Shorten("https://example.com/docs?page=2", "docs-2");
        Assert.Equal(201, created.Status);
        Assert.EndsWith("/links/docs-2", created.Header("Location"));
        Assert.Equal("docs-2", (string?)created.Json["code"]);
        Assert.Equal("https://example.com/docs?page=2", (string?)created.Json["url"]);
        Assert.Equal(0, (int?)created.Json["clicks"]);
        var followed = await Get("/docs-2");
        Assert.Equal((302, "https://example.com/docs?page=2"), (followed.Status, followed.Header("Location")));
    }

    [Fact]
    public async Task GeneratedCodesAreSevenLettersOrDigitsAndUnique()
    {
        var codes = new HashSet<string>();
        for (var i = 0; i < 40; i++)
        {
            var code = (string?)(await Shorten($"https://example.com/{i}")).Json["code"] ?? "";
            Assert.Matches("^[A-Za-z0-9]{7}$", code);
            codes.Add(code);
        }

        Assert.Equal(40, codes.Count);
    }

    [Theory]
    [InlineData("ftp://example.com/file")]
    [InlineData("/relative/path")]
    [InlineData("javascript:alert(1)")]
    [InlineData("not a url")]
    [InlineData("https://")]
    [InlineData("https://exam ple.com")]
    [InlineData("")]
    [InlineData(null)]
    public async Task OnlyAbsoluteHttpAndHttpsUrlsAreAccepted(string? url)
    {
        Assert.Equal(400, (await Shorten(url)).Status);
        Assert.Equal(201, (await Shorten("http://example.com")).Status);
    }

    [Fact]
    public async Task CustomCodesMustBeValidAndFree()
    {
        foreach (var code in new[] { "ab", "has space", new string('x', 21), "tab\tcode" })
        {
            Assert.Equal((code, 400), (code, (await Shorten("https://example.com", code)).Status));
        }

        Assert.Equal(201, (await Shorten("https://example.com", "taken-code")).Status);
        var taken = await Shorten("https://other.com", "taken-code");
        Assert.Equal((409, "code taken-code is taken"), (taken.Status, (string?)taken.Json["detail"]));
        Assert.StartsWith("https://example.com", (string?)(await Get("/links/taken-code")).Json["url"]);
    }

    [Fact]
    public async Task UnknownCodesAre404()
    {
        foreach (var path in new[] { "/nope-nope", "/links/nope-nope" })
        {
            var answer = await Get(path);
            Assert.Equal((404, "no link nope-nope"), (answer.Status, (string?)answer.Json["detail"]));
        }
    }

    [Fact]
    public async Task EveryRedirectCountsOneClickEvenConcurrently()
    {
        await Shorten("https://example.com/hot", "hot-link");
        await Parallel.ForAsync(0, 1000, new ParallelOptions { MaxDegreeOfParallelism = 8 }, async (_, _) =>
            Assert.Equal(302, (await Get("/hot-link")).Status));
        Assert.Equal(1000, (int?)(await Get("/links/hot-link")).Json["clicks"]);
    }

    [Fact]
    public async Task TopListsTheMostClickedFirstAndTiesByCode()
    {
        foreach (var (code, clicks) in new[] { ("top-d", 1), ("top-a", 2), ("top-b", 3), ("top-c", 2) })
        {
            await Shorten($"https://example.com/{code}", code);
            for (var i = 0; i < clicks; i++)
            {
                await Get($"/{code}");
            }
        }

        var top = (await Get("/links/top?limit=3")).Json.AsArray();
        Assert.Equal(["top-b 3", "top-a 2", "top-c 2"], top.Select(link => $"{link?["code"]} {link?["clicks"]}"));
        Assert.Equal(4, (await Get("/links/top")).Json.AsArray().Count);
    }

    [Theory]
    [InlineData("0")]
    [InlineData("-1")]
    [InlineData("101")]
    [InlineData("many")]
    public async Task ALimitOutOfRangeIs400(string limit) =>
        Assert.Equal(400, (await Get($"/links/top?limit={limit}")).Status);
}

using System.Security.Cryptography;
using System.Text;
using Xunit;

namespace Dojo.Tests;

public class ValetKeysGradingTests
{
    private static readonly byte[] Secret = "0123456789abcdef0123456789abcdef"u8.ToArray();
    private static readonly TimeSpan Minute = TimeSpan.FromMinutes(1);
    private readonly FakeClock clock = new();
    private readonly ValetKeys keys;

    public ValetKeysGradingTests() => keys = new ValetKeys(Secret, clock);

    [Fact]
    public void The_url_has_the_documented_shape_and_signature()
    {
        var url = keys.Issue("photos/2026/a.jpg", Permission.Read, 5 * Minute, 2048);
        var exp = clock.GetUtcNow().ToUnixTimeSeconds() + 300;
        var message = Encoding.UTF8.GetBytes($"photos/2026/a.jpg\nread\n{exp}\n2048");
        var sig = Convert.ToHexStringLower(HMACSHA256.HashData(Secret, message));
        Assert.Equal($"/objects/photos/2026/a.jpg?perm=read&exp={exp}&max=2048&sig={sig}", url);
    }

    [Fact]
    public void Any_change_to_the_signed_fields_breaks_the_signature()
    {
        var url = keys.Issue("uploads/cat.jpg", Permission.Read, 10 * Minute, 1000);
        Assert.Equal(Check.Ok, keys.Verify(url, Permission.Read, 0));
        var exp = clock.GetUtcNow().ToUnixTimeSeconds() + 600;
        (string From, string To, Permission Needed)[] changes =
        [
            ("uploads/cat.jpg", "uploads/dog.jpg", Permission.Read),
            ("perm=read", "perm=write", Permission.Write),
            ($"exp={exp}", $"exp={exp + 86_400}", Permission.Read),
            ("sig=", "sig=0", Permission.Read),
        ];
        Assert.All(changes, change => Assert.Equal(
            Check.BadSignature, keys.Verify(url.Replace(change.From, change.To), change.Needed, 0)));
        var other = new ValetKeys(new byte[32], clock);
        Assert.Equal(Check.BadSignature, other.Verify(url, Permission.Read, 0));
    }

    [Fact]
    public void The_key_expires_at_its_second()
    {
        var url = keys.Issue("a.txt", Permission.Read, TimeSpan.FromSeconds(30), 10);
        clock.Advance(TimeSpan.FromSeconds(29));
        Assert.Equal(Check.Ok, keys.Verify(url, Permission.Read, 1));
        clock.Advance(TimeSpan.FromSeconds(1));
        Assert.Equal(Check.Expired, keys.Verify(url, Permission.Read, 1));
    }

    [Fact]
    public void Permission_and_size_are_enforced_after_the_signature_and_expiry()
    {
        var url = keys.Issue("in/report.pdf", Permission.Write, Minute, 100);
        Assert.Equal(Check.WrongPermission, keys.Verify(url, Permission.Read, 101));
        Assert.Equal(Check.Ok, keys.Verify(url, Permission.Write, 100));
        Assert.Equal(Check.TooLarge, keys.Verify(url, Permission.Write, 101));
        clock.Advance(2 * Minute);
        Assert.Equal(Check.Expired, keys.Verify(url, Permission.Read, 101));
    }

    [Fact]
    public void The_parameters_may_come_in_any_order()
    {
        var parts = keys.Issue("a.txt", Permission.Read, Minute, 10).Split('?');
        var shuffled = string.Join('&', parts[1].Split('&').OrderDescending());
        Assert.Equal(Check.Ok, keys.Verify($"{parts[0]}?{shuffled}", Permission.Read, 0));
    }

    [Fact]
    public void Urls_that_do_not_parse_are_malformed()
    {
        var url = keys.Issue("a.txt", Permission.Read, Minute, 10);
        string[] bad =
        [
            "",
            url.Replace("/objects/", "/files/"),
            url[..url.IndexOf('?')],
            url.Replace("&max=10", ""),
            $"{url}&max=10",
            $"{url}&debug=1",
            url.Replace("max=10", "max=ten"),
            url.Replace("max=10", "max="),
            url.Replace("perm=read", "perm=admin"),
            url.Replace("/objects/a.txt", "/objects/../etc/passwd"),
        ];
        Assert.All(bad, broken => Assert.Equal(Check.Malformed, keys.Verify(broken, Permission.Read, 0)));
    }

    [Fact]
    public void Issue_refuses_wide_or_long_lived_keys()
    {
        Assert.ThrowsAny<ArgumentException>(
            () => keys.Issue("a.txt", Permission.Read, ValetKeys.MaxTtl + TimeSpan.FromSeconds(1), 10));
        Assert.ThrowsAny<ArgumentException>(() => keys.Issue("a.txt", Permission.Read, TimeSpan.Zero, 10));
        Assert.ThrowsAny<ArgumentException>(() => keys.Issue("a.txt", Permission.Read, Minute, 0));
        string[] bad = ["", "../secret", "a/../b", "/abs", "a//b", "a b", "a?b", "a&sig=x", "a\n", new('a', 257)];
        Assert.All(bad, key => Assert.ThrowsAny<ArgumentException>(() => keys.Issue(key, Permission.Read, Minute, 10)));
        Assert.StartsWith("/objects/aaa", keys.Issue(new string('a', 256), Permission.Read, ValetKeys.MaxTtl, 10));
    }

    [Fact]
    public void The_secret_must_be_long_and_is_copied()
    {
        Assert.ThrowsAny<ArgumentException>(() => new ValetKeys(new byte[31], clock));
        byte[] secret = [.. Secret];
        var own = new ValetKeys(secret, clock);
        var url = own.Issue("a.txt", Permission.Read, Minute, 10);
        secret[0] = 0;
        Assert.Equal(Check.Ok, own.Verify(url, Permission.Read, 0));
    }
}

using Xunit;

namespace Dojo.Tests;

public class ValetKeyTests
{
    [Fact]
    public void A_tampered_size_limit_is_caught()
    {
        var keys = new ValetKeys("0123456789abcdef0123456789abcdef"u8.ToArray(), new FakeClock());
        var url = keys.Issue("uploads/cat.jpg", Permission.Write, TimeSpan.FromMinutes(10), 1_000_000);
        Assert.Equal(Check.Ok, keys.Verify(url, Permission.Write, 500_000));
        var tampered = url.Replace("max=1000000", "max=9000000000");
        Assert.Equal(Check.BadSignature, keys.Verify(tampered, Permission.Write, 5_000_000));
    }

    [Fact]
    public void A_large_payload_travels_as_a_claim()
    {
        var claims = new ClaimCheck(new InMemoryBlobStore(), 16);
        var big = "a payload that is longer than sixteen bytes"u8.ToArray();
        var envelope = claims.Wrap(big);
        Assert.NotNull(envelope.Claim);
        Assert.Equal(big, claims.Unwrap(envelope));
    }
}

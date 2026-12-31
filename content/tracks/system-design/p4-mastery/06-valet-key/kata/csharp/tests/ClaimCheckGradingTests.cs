using System.Security.Cryptography;
using Xunit;

namespace Dojo.Tests;

public class ClaimCheckGradingTests
{
    private readonly InMemoryBlobStore store = new();
    private readonly ClaimCheck claims;

    public ClaimCheckGradingTests() => claims = new ClaimCheck(store, 8);

    [Fact]
    public void Up_to_the_limit_the_payload_travels_inline_and_the_store_is_not_touched()
    {
        var envelope = claims.Wrap("12345678"u8.ToArray());
        Assert.Null(envelope.Claim);
        Assert.Equal("12345678"u8.ToArray(), envelope.Inline);
        Assert.Equal("12345678"u8.ToArray(), claims.Unwrap(envelope));
        Assert.Equal(0, store.Puts);
    }

    [Fact]
    public void The_claim_is_the_content_hash()
    {
        var payload = "123456789"u8.ToArray();
        var envelope = claims.Wrap(payload);
        Assert.Equal($"sha256:{Convert.ToHexStringLower(SHA256.HashData(payload))}", envelope.Claim);
        Assert.Null(envelope.Inline);
        Assert.Equal(payload, claims.Unwrap(envelope));
    }

    [Fact]
    public void The_same_payload_is_stored_once()
    {
        var first = claims.Wrap("a large payload"u8.ToArray());
        Assert.Equal(first, claims.Wrap("a large payload"u8.ToArray()));
        Assert.Equal(1, store.Puts);
        claims.Wrap("another large payload"u8.ToArray());
        Assert.Equal(2, store.Puts);
    }

    [Fact]
    public void Neither_side_shares_its_arrays_with_the_caller()
    {
        var small = "tiny"u8.ToArray();
        var envelope = claims.Wrap(small);
        small[0] = 0;
        var result = claims.Unwrap(envelope);
        Assert.Equal("tiny"u8.ToArray(), result);
        result[0] = 0;
        Assert.Equal("tiny"u8.ToArray(), claims.Unwrap(envelope));
    }

    [Fact]
    public void A_missing_or_corrupted_blob_is_an_error_naming_the_claim()
    {
        var envelope = claims.Wrap("a large payload"u8.ToArray());
        store.Tamper(envelope.Claim!, "something else"u8.ToArray());
        var corrupted = Assert.Throws<InvalidOperationException>(() => claims.Unwrap(envelope));
        Assert.Contains(envelope.Claim!, corrupted.Message);
        var missing = Assert.Throws<InvalidOperationException>(() => claims.Unwrap(new Envelope(null, "sha256:00")));
        Assert.Contains("sha256:00", missing.Message);
    }

    [Fact]
    public void The_limit_must_not_be_negative() =>
        Assert.ThrowsAny<ArgumentException>(() => new ClaimCheck(store, -1));
}

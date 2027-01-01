using System.Security.Cryptography;

namespace Dojo;

/// <summary>Small payloads travel inline; large ones go to the blob store under their content hash.</summary>
public sealed class ClaimCheck
{
    private readonly IBlobStore store;
    private readonly int inlineLimit;

    public ClaimCheck(IBlobStore store, int inlineLimit)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(inlineLimit);
        this.store = store;
        this.inlineLimit = inlineLimit;
    }

    /// <summary>The payload itself, or a claim on the blob store.</summary>
    public Envelope Wrap(byte[] payload)
    {
        if (payload.Length <= inlineLimit)
        {
            return new Envelope([.. payload], null);
        }
        var claim = ContentId(payload);
        if (store.Get(claim) is null)
        {
            store.Put(claim, payload);
        }
        return new Envelope(null, claim);
    }

    /// <summary>The payload, checked against its claim.</summary>
    public byte[] Unwrap(Envelope envelope)
    {
        if (envelope.Claim is not { } claim)
        {
            return [.. envelope.Inline ?? []];
        }
        var payload = store.Get(claim) ?? throw new InvalidOperationException($"claim not found: {claim}");
        return ContentId(payload) == claim
            ? payload
            : throw new InvalidOperationException($"claim corrupted: {claim}");
    }

    private static string ContentId(byte[] payload) =>
        $"sha256:{Convert.ToHexStringLower(SHA256.HashData(payload))}";
}

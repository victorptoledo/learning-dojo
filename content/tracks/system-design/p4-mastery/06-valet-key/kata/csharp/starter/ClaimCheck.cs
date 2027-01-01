using System.Security.Cryptography;

namespace Dojo;

/// <summary>Small payloads travel inline; large ones go to the blob store under their content hash.</summary>
public sealed class ClaimCheck
{
    public ClaimCheck(IBlobStore store, int inlineLimit)
    {
        throw new NotImplementedException("todo claim check");
    }

    /// <summary>The payload itself, or a claim on the blob store.</summary>
    public Envelope Wrap(byte[] payload)
    {
        throw new NotImplementedException("todo wrap");
    }

    /// <summary>The payload, checked against its claim.</summary>
    public byte[] Unwrap(Envelope envelope)
    {
        throw new NotImplementedException("todo unwrap");
    }
}

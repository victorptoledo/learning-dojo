using System.Globalization;
using System.Security.Cryptography;
using System.Text.RegularExpressions;
using System.Text;

namespace Dojo;

/// <summary>Issues and checks signed URLs that open one object, for a short time and up to a size.</summary>
public sealed class ValetKeys
{
    public static readonly TimeSpan MaxTtl = TimeSpan.FromHours(1);

    public ValetKeys(byte[] secret, TimeProvider clock)
    {
        throw new NotImplementedException("todo valet keys");
    }

    /// <summary>A signed URL for one object.</summary>
    public string Issue(string objectKey, Permission permission, TimeSpan ttl, long maxBytes)
    {
        throw new NotImplementedException("todo issue");
    }

    /// <summary>The first check that fails, or Ok.</summary>
    public Check Verify(string url, Permission needed, long contentLength)
    {
        throw new NotImplementedException("todo verify");
    }
}

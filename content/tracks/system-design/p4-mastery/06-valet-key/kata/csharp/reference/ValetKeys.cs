using System.Globalization;
using System.Security.Cryptography;
using System.Text.RegularExpressions;
using System.Text;

namespace Dojo;

/// <summary>Issues and checks signed URLs that open one object, for a short time and up to a size.</summary>
public sealed partial class ValetKeys
{
    public static readonly TimeSpan MaxTtl = TimeSpan.FromHours(1);
    private const string Prefix = "/objects/";

    private readonly byte[] secret;
    private readonly TimeProvider clock;

    public ValetKeys(byte[] secret, TimeProvider clock)
    {
        if (secret.Length < 32)
        {
            throw new ArgumentException("the secret needs at least 32 bytes");
        }
        this.secret = [.. secret];
        this.clock = clock;
    }

    /// <summary>A signed URL for one object.</summary>
    public string Issue(string objectKey, Permission permission, TimeSpan ttl, long maxBytes)
    {
        if (!ValidKey(objectKey))
        {
            throw new ArgumentException($"invalid object key: {objectKey}");
        }
        ArgumentOutOfRangeException.ThrowIfLessThanOrEqual(ttl, TimeSpan.Zero);
        ArgumentOutOfRangeException.ThrowIfGreaterThan(ttl, MaxTtl);
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(maxBytes);
        var perm = Name(permission);
        var exp = (clock.GetUtcNow() + ttl).ToUnixTimeSeconds().ToString(CultureInfo.InvariantCulture);
        var max = maxBytes.ToString(CultureInfo.InvariantCulture);
        return $"{Prefix}{objectKey}?perm={perm}&exp={exp}&max={max}&sig={Sign(objectKey, perm, exp, max)}";
    }

    /// <summary>The first check that fails, or Ok.</summary>
    public Check Verify(string url, Permission needed, long contentLength)
    {
        var question = url.IndexOf('?');
        if (question < 0 || !url.StartsWith(Prefix, StringComparison.Ordinal))
        {
            return Check.Malformed;
        }
        var objectKey = url[Prefix.Length..question];
        var fields = new Dictionary<string, string>();
        foreach (var pair in url[(question + 1)..].Split('&'))
        {
            if (pair.Split('=', 2) is not [var name, var value] || !fields.TryAdd(name, value))
            {
                return Check.Malformed;
            }
        }
        if (!ValidKey(objectKey) || fields.Count != 4 || !fields.TryGetValue("sig", out var sig)
            || !fields.TryGetValue("perm", out var perm) || perm is not ("read" or "write")
            || !TryNumber(fields, "exp", out var exp) || !TryNumber(fields, "max", out var max))
        {
            return Check.Malformed;
        }
        var expected = Sign(objectKey, perm, fields["exp"], fields["max"]);
        if (!CryptographicOperations.FixedTimeEquals(Encoding.UTF8.GetBytes(expected), Encoding.UTF8.GetBytes(sig)))
        {
            return Check.BadSignature;
        }
        if (clock.GetUtcNow().ToUnixTimeSeconds() >= exp)
        {
            return Check.Expired;
        }
        if (perm != Name(needed))
        {
            return Check.WrongPermission;
        }
        return contentLength > max ? Check.TooLarge : Check.Ok;
    }

    private string Sign(params string[] fields) => Convert.ToHexStringLower(
        HMACSHA256.HashData(secret, Encoding.UTF8.GetBytes(string.Join('\n', fields))));

    private static string Name(Permission permission) => permission == Permission.Read ? "read" : "write";

    private static bool TryNumber(Dictionary<string, string> fields, string name, out long number)
    {
        number = 0;
        return fields.TryGetValue(name, out var text)
            && long.TryParse(text, NumberStyles.None, CultureInfo.InvariantCulture, out number);
    }

    private static bool ValidKey(string objectKey) =>
        KeyPattern().IsMatch(objectKey) && !objectKey.Contains("..") && !objectKey.Contains("//");

    [GeneratedRegex(@"\A[A-Za-z0-9][A-Za-z0-9._/-]{0,255}\z")]
    private static partial Regex KeyPattern();
}

using System.Collections.Concurrent;
using System.Security.Cryptography;
using System.Text;

namespace Dojo;

/// <summary>
/// The tenants (the companies that bill their customers through this API) and their API keys,
/// stored as SHA-256 hashes. Written for you. Two tenants are seeded for trying the API by hand;
/// the tests register their own.
/// </summary>
public sealed class Tenants
{
    private readonly ConcurrentDictionary<string, string> tenantByKeyHash = new()
    {
        [Hash("bk_test_northwind_try_me")] = "northwind",
        [Hash("bk_test_contoso_try_me")] = "contoso",
    };

    /// <summary>Registers a tenant and returns its new API key.</summary>
    public string Register(string tenant)
    {
        var key = $"bk_test_{RandomNumberGenerator.GetHexString(32, lowercase: true)}";
        tenantByKeyHash[Hash(key)] = tenant;
        return key;
    }

    /// <summary>The tenant this key belongs to, or null for an unknown key.</summary>
    public string? Authenticate(string key) => tenantByKeyHash.GetValueOrDefault(Hash(key));

    private static string Hash(string key) => Convert.ToHexStringLower(SHA256.HashData(Encoding.UTF8.GetBytes(key)));
}

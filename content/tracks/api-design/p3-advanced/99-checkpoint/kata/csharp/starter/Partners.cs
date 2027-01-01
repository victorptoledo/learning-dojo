using System.Collections.Concurrent;
using System.Security.Cryptography;
using System.Text;

namespace Dojo;

/// <summary>A partner, the scopes its key grants and the secret its webhooks are signed with.</summary>
public sealed record Partner(string Id, IReadOnlySet<string> Scopes, string WebhookSecret);

/// <summary>What a partner is given once, when it registers.</summary>
public sealed record Credentials(string ApiKey, string WebhookSecret);

/// <summary>
/// The partners and their API keys. Written for you. Only a SHA-256 hash of each key is kept, as a
/// key store should. Two partners are seeded for trying the API by hand; the tests register their
/// own.
/// </summary>
public sealed class Partners
{
    private readonly ConcurrentDictionary<string, Partner> byKeyHash = new();

    public Partners()
    {
        Add("dk_test_acme_try_me_with_curl", "acme", ["exports:read", "exports:write"], "acme webhook secret!"u8);
        Add("dk_test_globex_read_only_key", "globex", ["exports:read"], "globex webhook secret"u8);
    }

    /// <summary>Registers a partner with these scopes and returns its new key and webhook secret.</summary>
    public Credentials Register(string partnerId, params string[] scopes)
    {
        var apiKey = $"dk_test_{RandomNumberGenerator.GetHexString(32, lowercase: true)}";
        return new Credentials(apiKey, Add(apiKey, partnerId, scopes, RandomNumberGenerator.GetBytes(24)).WebhookSecret);
    }

    /// <summary>The partner this key belongs to, or null for an unknown key.</summary>
    public Partner? Authenticate(string apiKey) => byKeyHash.GetValueOrDefault(Hash(apiKey));

    private Partner Add(string apiKey, string id, string[] scopes, ReadOnlySpan<byte> secret) =>
        byKeyHash[Hash(apiKey)] = new Partner(id, scopes.ToHashSet(), $"whsec_{Convert.ToBase64String(secret)}");

    private static string Hash(string apiKey) =>
        Convert.ToHexStringLower(SHA256.HashData(Encoding.UTF8.GetBytes(apiKey)));
}

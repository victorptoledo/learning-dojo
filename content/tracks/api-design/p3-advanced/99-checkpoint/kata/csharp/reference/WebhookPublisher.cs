using System.Globalization;
using System.Security.Cryptography;
using System.Text.Json.Serialization;
using System.Text.Json;
using System.Text;

namespace Dojo;

public sealed record EventData(string ExportId, string Status, string? ResultUrl);

/// <summary>Signed webhooks (Standard Webhooks), delivered at least once with exponential backoff.</summary>
public sealed class WebhookPublisher(WebhookSender sender, BackgroundJobs jobs, Ticker ticker)
{
    private static readonly int[] RetryDelaysInSeconds = [10, 20, 40, 80];

    private static readonly JsonSerializerOptions Json = new(JsonSerializerDefaults.Web)
    {
        DefaultIgnoreCondition = JsonIgnoreCondition.WhenWritingNull,
    };

    private int count;

    public Task PublishAsync(Partner partner, string type, EventData data)
    {
        var id = $"evt_{Interlocked.Increment(ref count)}";
        var createdAt = ticker.Now.ToString("yyyy-MM-dd'T'HH:mm:ss.FFFFFFF'Z'", CultureInfo.InvariantCulture);
        return AttemptAsync(partner, id, JsonSerializer.Serialize(new { id, type, createdAt, data }, Json), 0);
    }

    private async Task AttemptAsync(Partner partner, string id, string body, int retries)
    {
        var timestamp = $"{ticker.Now.ToUnixTimeSeconds()}";
        var status = await sender.DeliverAsync(partner.Id, new Dictionary<string, string>
        {
            ["content-type"] = "application/json",
            ["webhook-id"] = id,
            ["webhook-timestamp"] = timestamp,
            ["webhook-signature"] = Sign(partner.WebhookSecret, $"{id}.{timestamp}.{body}"),
        }, body);
        if (status is < 200 or > 299 && retries < RetryDelaysInSeconds.Length)
        {
            jobs.Schedule(
                TimeSpan.FromSeconds(RetryDelaysInSeconds[retries]), () => AttemptAsync(partner, id, body, retries + 1));
        }
    }

    /// <summary>The content is "id.timestamp.body", with the exact body you send.</summary>
    private static string Sign(string secret, string content)
    {
        var key = Convert.FromBase64String(secret["whsec_".Length..]);
        return $"v1,{Convert.ToBase64String(HMACSHA256.HashData(key, Encoding.UTF8.GetBytes(content)))}";
    }
}

namespace Dojo;

/// <summary>One attempt to deliver a webhook, and the status the partner's endpoint answered.</summary>
public sealed record Delivery(string PartnerId, IReadOnlyDictionary<string, string> Headers, string Body, int Status);

/// <summary>
/// The outbound HTTP client that POSTs webhooks to each partner's registered endpoint. Written for
/// you, as a fake: it records every delivery, and the tests can make an endpoint answer 503 for a
/// while.
/// </summary>
public sealed class WebhookSender
{
    private readonly Lock gate = new();
    private readonly List<Delivery> deliveries = [];
    private readonly Dictionary<string, int> failures = [];

    /// <summary>POSTs the body with these headers to the partner's endpoint and returns its status.</summary>
    public Task<int> DeliverAsync(string partnerId, IReadOnlyDictionary<string, string> headers, string body)
    {
        lock (gate)
        {
            var left = failures.GetValueOrDefault(partnerId);
            failures[partnerId] = Math.Max(0, left - 1);
            var status = left > 0 ? 503 : 204;
            deliveries.Add(new Delivery(partnerId, headers.ToDictionary(StringComparer.OrdinalIgnoreCase), body, status));
            return Task.FromResult(status);
        }
    }

    /// <summary>Makes the partner's endpoint answer 503 to its next deliveries.</summary>
    public void FailNext(string partnerId, int times)
    {
        lock (gate)
        {
            failures[partnerId] = times;
        }
    }

    /// <summary>Every delivery attempt to this partner, in order.</summary>
    public IReadOnlyList<Delivery> DeliveriesTo(string partnerId)
    {
        lock (gate)
        {
            return [.. deliveries.Where(delivery => delivery.PartnerId == partnerId)];
        }
    }
}

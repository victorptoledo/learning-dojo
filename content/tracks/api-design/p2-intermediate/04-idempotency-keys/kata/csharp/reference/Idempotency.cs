using System.Collections.Concurrent;

namespace Dojo;

/// <summary>
/// Makes a non-idempotent operation safe to retry: the first request with a key runs, later
/// requests with the same key get the first answer again.
/// </summary>
public sealed class Idempotency(Ticker ticker)
{
    public const string Replayed = "Idempotent-Replayed";

    private static readonly TimeSpan KeptFor = TimeSpan.FromHours(24);

    private readonly ConcurrentDictionary<(string Client, string Key), Slot> slots = [];

    /// <summary>Runs the action at most once per client and key.</summary>
    /// <param name="client">who is calling (X-Api-Key): keys of different clients never clash</param>
    /// <param name="key">the Idempotency-Key header, or null when the client sent none</param>
    /// <param name="operation">the method and path, for example "POST /payments"</param>
    /// <param name="request">the request body; records compare by value</param>
    /// <param name="action">the operation itself</param>
    public async Task<Reply> ExecuteAsync(
        string client, string? key, string operation, object request, Func<Task<Reply>> action)
    {
        if (string.IsNullOrWhiteSpace(key))
        {
            throw new KeyMissingException();
        }

        var id = (client, key);
        var mine = new Slot((operation, request), ticker.Now);
        var slot = slots.GetOrAdd(id, mine);
        while (slot != mine && mine.FirstUsed >= slot.FirstUsed + KeptFor)
        {
            slots.TryRemove(KeyValuePair.Create(id, slot));
            slot = slots.GetOrAdd(id, mine);
        }

        if (slot == mine)
        {
            return await RunAsync(id, mine, action);
        }

        if (!slot.Fingerprint.Equals(mine.Fingerprint))
        {
            throw new KeyReusedException(key);
        }

        var reply = slot.Reply ?? throw new RequestInProgressException(key);
        return reply with { Headers = reply.Headers.SetItem(Replayed, "true") };
    }

    private async Task<Reply> RunAsync((string, string) id, Slot mine, Func<Task<Reply>> action)
    {
        try
        {
            var reply = await action();
            mine.Reply = reply.Status < 500 ? reply : null;
            return reply;
        }
        finally
        {
            if (mine.Reply is null)
            {
                // It threw or answered 5xx, so nothing happened: let the client retry.
                slots.TryRemove(KeyValuePair.Create(id, mine));
            }
        }
    }

    /// <summary>One key: the fingerprint of its request, when it was first used, and its reply once done.</summary>
    private sealed class Slot((string Operation, object Request) fingerprint, DateTimeOffset firstUsed)
    {
        private volatile Reply? reply;

        public (string Operation, object Request) Fingerprint => fingerprint;

        public DateTimeOffset FirstUsed => firstUsed;

        public Reply? Reply
        {
            get => reply;
            set => reply = value;
        }
    }
}

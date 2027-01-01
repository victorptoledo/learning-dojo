namespace Dojo;

/// <summary>
/// Makes a non-idempotent operation safe to retry: the first request with a key runs, later
/// requests with the same key get the first answer again.
/// </summary>
public sealed class Idempotency(Ticker ticker)
{
    public const string Replayed = "Idempotent-Replayed";

    private static readonly TimeSpan KeptFor = TimeSpan.FromHours(24);

    /// <summary>Runs the action at most once per client and key.</summary>
    /// <param name="client">who is calling (X-Api-Key): keys of different clients never clash</param>
    /// <param name="key">the Idempotency-Key header, or null when the client sent none</param>
    /// <param name="operation">the method and path, for example "POST /payments"</param>
    /// <param name="request">the request body; records compare by value</param>
    /// <param name="action">the operation itself</param>
    public Task<Reply> ExecuteAsync(
        string client, string? key, string operation, object request, Func<Task<Reply>> action)
    {
        throw new NotImplementedException("todo");
    }
}

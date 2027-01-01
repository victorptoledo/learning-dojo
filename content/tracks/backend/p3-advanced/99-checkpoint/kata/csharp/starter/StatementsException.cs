namespace Dojo;

/// <summary>The errors of the API, with the status of their answer. Written for you.</summary>
public sealed class StatementsException : Exception
{
    private StatementsException(int status, string message, TimeSpan? retryAfter = null)
        : base(message) => (Status, RetryAfter) = (status, retryAfter);

    public int Status { get; }

    public TimeSpan? RetryAfter { get; }

    public static StatementsException Unauthenticated() => new(401, "no authenticated user");

    /// <summary>The same answer whether the account does not exist or belongs to someone else.</summary>
    public static StatementsException AccountNotFound() => new(404, "account not found");

    public static StatementsException BadRequest(string message) => new(400, message);

    /// <summary>503 with a Retry-After header in seconds.</summary>
    public static StatementsException RatesUnavailable(TimeSpan retryAfter) =>
        new(503, "exchange rates are unavailable", retryAfter);
}

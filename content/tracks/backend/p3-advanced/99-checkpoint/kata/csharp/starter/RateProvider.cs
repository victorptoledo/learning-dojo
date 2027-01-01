namespace Dojo;

/// <summary>A failure worth retrying: a timeout, a dropped connection, a 503.</summary>
public sealed class TransientException(string message) : Exception(message);

/// <summary>The service does not know this pair: the request is wrong, and retrying will not help.</summary>
public sealed class UnknownCurrencyException(string from, string to) : Exception($"no rate from {from} to {to}");

/// <summary>The exchange-rates service, a remote dependency.</summary>
public interface IRateProvider
{
    /// <summary>How many "to" one "from" buys. Throws TransientException or UnknownCurrencyException.</summary>
    Task<decimal> RateAsync(string from, string to);
}

/// <summary>Fixed rates, and it can be told to time out or go down.</summary>
public sealed class FakeRates : IRateProvider
{
    public Dictionary<string, decimal> Rates { get; } = new()
    {
        ["USD:EUR"] = 0.9137m,
        ["USD:GBP"] = 0.7854m,
        ["EUR:USD"] = 1.0945m,
    };

    /// <summary>This many calls time out.</summary>
    public int FailuresLeft { get; set; }

    /// <summary>While true, every call fails.</summary>
    public bool Down { get; set; }

    /// <summary>How many times the service was called.</summary>
    public int Calls { get; private set; }

    public async Task<decimal> RateAsync(string from, string to)
    {
        await Task.Yield();
        Calls++;
        if (Down)
        {
            throw new TransientException("rates service unavailable");
        }

        if (FailuresLeft > 0)
        {
            FailuresLeft--;
            throw new TransientException("rates service timed out");
        }

        return Rates.TryGetValue($"{from}:{to}", out var rate) ? rate : throw new UnknownCurrencyException(from, to);
    }
}

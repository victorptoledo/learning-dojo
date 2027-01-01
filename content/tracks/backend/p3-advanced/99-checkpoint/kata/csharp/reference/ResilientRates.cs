namespace Dojo;

/// <summary>Asks the rates service, and survives it.</summary>
public sealed class ResilientRates(
    IRateProvider provider, RetryPolicy retry, CircuitBreaker breaker, Func<TimeSpan, Task> sleep, Database database)
{
    /// <summary>The current rate, or the last known one while the service cannot answer.</summary>
    public async Task<RateQuote> RateAsync(string from, string to)
    {
        if (from == to)
        {
            return new RateQuote(1, Stale: false);
        }

        var pair = $"{from}:{to}";
        try
        {
            var rate = await FetchAsync(from, to);
            database.SaveRate(pair, rate);
            return new RateQuote(rate, Stale: false);
        }
        catch (Exception unavailable) when (unavailable is TransientException or CircuitOpenException)
        {
            return database.LastRate(pair) is { } last
                ? new RateQuote(last, Stale: true)
                : throw StatementsException.RatesUnavailable(breaker.OpenDuration);
        }
    }

    /// <summary>Retries timeouts; an open circuit or an unknown currency ends it at once.</summary>
    private async Task<decimal> FetchAsync(string from, string to)
    {
        for (var attempt = 1; ;)
        {
            try
            {
                return await breaker.CallAsync(() => provider.RateAsync(from, to));
            }
            catch (TransientException) when (attempt < retry.MaxAttempts)
            {
                attempt++;
            }

            await sleep(retry.DelayBefore(attempt));
        }
    }
}

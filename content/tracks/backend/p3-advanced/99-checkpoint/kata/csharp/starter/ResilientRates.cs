namespace Dojo;

/// <summary>Asks the rates service, and survives it.</summary>
public sealed class ResilientRates(
    IRateProvider provider, RetryPolicy retry, CircuitBreaker breaker, Func<TimeSpan, Task> sleep, Database database)
{
    private readonly IRateProvider provider = provider;
    private readonly RetryPolicy retry = retry;
    private readonly CircuitBreaker breaker = breaker;
    private readonly Func<TimeSpan, Task> sleep = sleep;
    private readonly Database database = database;

    /// <summary>The current rate, or the last known one while the service cannot answer.</summary>
    public Task<RateQuote> RateAsync(string from, string to) =>
        throw new NotImplementedException("todo retry through the breaker, and fall back on the last known rate");
}

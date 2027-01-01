namespace Dojo;

/// <summary>Calls through the circuit breaker and retries transient failures with backoff.</summary>
public sealed class ResilientClient(RetryPolicy retry, CircuitBreaker breaker, Func<TimeSpan, Task> sleep)
{
    private readonly RetryPolicy retry = retry;
    private readonly CircuitBreaker breaker = breaker;
    private readonly Func<TimeSpan, Task> sleep = sleep;

    /// <summary>The result of the first attempt that works.</summary>
    public Task<T> ExecuteAsync<T>(Func<Task<T>> call) =>
        throw new NotImplementedException("todo retry transient failures, with a delay before each new attempt");
}

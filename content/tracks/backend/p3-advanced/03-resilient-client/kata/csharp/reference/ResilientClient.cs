namespace Dojo;

/// <summary>Calls through the circuit breaker and retries transient failures with backoff.</summary>
public sealed class ResilientClient(RetryPolicy retry, CircuitBreaker breaker, Func<TimeSpan, Task> sleep)
{
    /// <summary>The result of the first attempt that works.</summary>
    public async Task<T> ExecuteAsync<T>(Func<Task<T>> call)
    {
        for (var attempt = 1; ; attempt++)
        {
            try
            {
                return await breaker.CallAsync(call);
            }
            catch (TransientException) when (attempt < retry.MaxAttempts)
            {
                await sleep(retry.DelayBefore(attempt + 1));
            }
        }
    }
}

namespace Dojo;

/// <summary>At most MaxAttempts attempts; the waits grow up to MaxDelay. Written for you.</summary>
public sealed record RetryPolicy(int MaxAttempts, TimeSpan InitialDelay, double Multiplier, TimeSpan MaxDelay)
{
    /// <summary>The wait before this attempt (2 is the first retry).</summary>
    public TimeSpan DelayBefore(int attempt)
    {
        if (attempt < 2)
        {
            return TimeSpan.Zero;
        }

        var delay = InitialDelay * Math.Pow(Multiplier, attempt - 2);
        return delay < MaxDelay ? delay : MaxDelay;
    }
}

/// <summary>The circuit is open: the call was not even attempted.</summary>
public sealed class CircuitOpenException() : Exception("circuit open");

/// <summary>
/// The breaker from the Resilient Client kata. Only a TransientException counts as a failure: a wrong
/// request (an unknown currency) says nothing about the health of the service.
/// </summary>
public sealed class CircuitBreaker(int failureThreshold, TimeSpan openDuration, TimeProvider clock)
{
    private readonly Lock gate = new();
    private int failures;
    private DateTimeOffset? openedAt;
    private bool trialRunning;

    public TimeSpan OpenDuration { get; } = openDuration;

    /// <summary>Runs the action, or throws CircuitOpenException without running it.</summary>
    public async Task<T> CallAsync<T>(Func<Task<T>> action)
    {
        bool isTrial;
        lock (gate)
        {
            isTrial = openedAt is not null;
            if (trialRunning || (openedAt is { } opened && clock.GetUtcNow() < opened + OpenDuration))
            {
                throw new CircuitOpenException();
            }

            trialRunning = isTrial;
        }

        try
        {
            var result = await action();
            lock (gate)
            {
                failures = 0;
                openedAt = null;
            }

            return result;
        }
        catch (TransientException)
        {
            lock (gate)
            {
                failures++;
                if (isTrial || failures >= failureThreshold)
                {
                    openedAt = clock.GetUtcNow();
                }
            }

            throw;
        }
        finally
        {
            lock (gate)
            {
                trialRunning &= !isTrial;
            }
        }
    }
}

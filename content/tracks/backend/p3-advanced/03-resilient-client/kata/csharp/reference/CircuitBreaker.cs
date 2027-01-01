namespace Dojo;

public enum CircuitState
{
    Closed,
    Open,
    HalfOpen,
}

/// <summary>Stops calling a dependency that keeps failing.</summary>
public sealed class CircuitBreaker(int failureThreshold, TimeSpan openDuration, TimeProvider clock)
{
    private readonly Lock gate = new();
    private CircuitState state;
    private int failures;
    private DateTimeOffset openedAt;
    private bool trialRunning;

    /// <summary>The current state, taking the clock into account.</summary>
    public CircuitState State
    {
        get
        {
            lock (gate)
            {
                if (state == CircuitState.Open && clock.GetUtcNow() >= openedAt + openDuration)
                {
                    state = CircuitState.HalfOpen;
                }

                return state;
            }
        }
    }

    /// <summary>Runs the action, or throws CircuitOpenException without running it.</summary>
    public async Task<T> CallAsync<T>(Func<Task<T>> action)
    {
        var trial = Admit();
        try
        {
            var result = await action();
            Record(trial, failed: false);
            return result;
        }
        catch
        {
            Record(trial, failed: true);
            throw;
        }
    }

    /// <summary>Whether this call is the trial.</summary>
    private bool Admit()
    {
        lock (gate)
        {
            var current = State;
            if (current == CircuitState.Open || trialRunning)
            {
                throw new CircuitOpenException();
            }

            return trialRunning = current == CircuitState.HalfOpen;
        }
    }

    private void Record(bool trial, bool failed)
    {
        lock (gate)
        {
            if (trial)
            {
                trialRunning = false;
            }
            else if (state != CircuitState.Closed)
            {
                return; // a call from before the circuit opened
            }

            failures = failed ? failures + 1 : 0;
            state = CircuitState.Closed;
            if (failed && (trial || failures >= failureThreshold))
            {
                state = CircuitState.Open;
                openedAt = clock.GetUtcNow();
            }
        }
    }
}

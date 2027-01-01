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
    private readonly int failureThreshold = failureThreshold;
    private readonly TimeSpan openDuration = openDuration;
    private readonly TimeProvider clock = clock;

    /// <summary>The current state, taking the clock into account.</summary>
    public CircuitState State => throw new NotImplementedException("todo return the current state");

    /// <summary>Runs the action, or throws CircuitOpenException without running it.</summary>
    public Task<T> CallAsync<T>(Func<Task<T>> action) =>
        throw new NotImplementedException("todo run the action through the state machine");
}

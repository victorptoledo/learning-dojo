namespace Dojo;

/// <summary>What an exploration found; the schedules are lists of thread numbers.</summary>
public sealed record Report(
    int States, IReadOnlySet<State> Finals, IReadOnlyList<int>? Violation, IReadOnlyList<int>? Deadlock)
{
    /// <summary>The values that a shared variable can have when every thread has finished.</summary>
    public IReadOnlySet<int> FinalValues(string variable) => Finals.Select(state => state.Shared[variable]).ToHashSet();
}

/// <summary>A thread did something the machine forbids, such as releasing a lock it does not hold.</summary>
public sealed class ProgramException(string message) : Exception(message);

/// <summary>The exploration reached more states than it was allowed to visit.</summary>
public sealed class StateSpaceTooLargeException(int maxStates) : Exception($"more than {maxStates} states");

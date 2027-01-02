namespace Dojo;

/// <summary>An explicit-state model checker for small concurrent programs.</summary>
public static class Checker
{
    /// <summary>Rejects unknown variables and bad jump targets.</summary>
    public static void Validate(IReadOnlyList<IReadOnlyList<Instr>> threads, IReadOnlyDictionary<string, int> shared)
    {
        throw new NotImplementedException("todo write Validate()");
    }

    public static State InitialState(IReadOnlyList<IReadOnlyList<Instr>> threads, IReadOnlyDictionary<string, int> shared)
    {
        throw new NotImplementedException("todo write InitialState()");
    }

    /// <summary>The threads that can take a step: not finished, and not waiting for a lock.</summary>
    public static IReadOnlyList<int> Enabled(IReadOnlyList<IReadOnlyList<Instr>> threads, State state)
    {
        throw new NotImplementedException("todo write Enabled()");
    }

    /// <summary>The state after one atomic step of a thread. The given state is not changed.</summary>
    public static State Step(IReadOnlyList<IReadOnlyList<Instr>> threads, State state, int thread)
    {
        throw new NotImplementedException("todo write Step()");
    }

    public static bool IsFinal(IReadOnlyList<IReadOnlyList<Instr>> threads, State state)
    {
        throw new NotImplementedException("todo write IsFinal()");
    }

    /// <summary>Runs a schedule from the initial state; each thread in it must be enabled.</summary>
    public static State Replay(
        IReadOnlyList<IReadOnlyList<Instr>> threads, IReadOnlyDictionary<string, int> shared, IReadOnlyList<int> schedule)
    {
        throw new NotImplementedException("todo write Replay()");
    }

    /// <summary>An invariant: at most one thread is at a critical instruction.</summary>
    public static Predicate<State> MutualExclusion(IReadOnlyList<IReadOnlyList<Instr>> threads)
    {
        throw new NotImplementedException("todo write MutualExclusion()");
    }

    /// <summary>Visits every reachable state once and reports shortest schedules to problems.</summary>
    public static Report Explore(
        IReadOnlyList<IReadOnlyList<Instr>> threads,
        IReadOnlyDictionary<string, int> shared,
        Predicate<State>? invariant = null,
        int maxStates = 100_000)
    {
        throw new NotImplementedException("todo write Explore()");
    }
}

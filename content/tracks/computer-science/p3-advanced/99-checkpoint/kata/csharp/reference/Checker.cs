using System.Collections.Immutable;

namespace Dojo;

/// <summary>An explicit-state model checker for small concurrent programs.</summary>
public static class Checker
{
    /// <summary>Rejects unknown variables and bad jump targets.</summary>
    public static void Validate(IReadOnlyList<IReadOnlyList<Instr>> threads, IReadOnlyDictionary<string, int> shared)
    {
        foreach (var (t, code) in threads.Index())
        {
            foreach (var (i, instr) in code.Index())
            {
                var problem = instr switch
                {
                    Load { Variable: var name } when !shared.ContainsKey(name) => $"unknown variable {name}",
                    Store { Variable: var name } when !shared.ContainsKey(name) => $"unknown variable {name}",
                    Cas { Variable: var name } when !shared.ContainsKey(name) => $"unknown variable {name}",
                    Jump(var target) when target < 0 || target > code.Count => $"jump target {target} is outside the thread",
                    JumpIf { Target: var target } when target < 0 || target > code.Count => $"jump target {target} is outside the thread",
                    _ => null,
                };
                if (problem is not null)
                {
                    throw new ArgumentException($"thread {t}, instruction {i}: {problem}");
                }
            }
        }
    }

    public static State InitialState(IReadOnlyList<IReadOnlyList<Instr>> threads, IReadOnlyDictionary<string, int> shared)
    {
        return new State(
            [.. threads.Select(_ => 0)], [.. threads.Select(_ => State.NoValues)], State.NoValues.AddRange(shared), State.NoValues);
    }

    /// <summary>The threads that can take a step: not finished, and not waiting for a lock.</summary>
    public static IReadOnlyList<int> Enabled(IReadOnlyList<IReadOnlyList<Instr>> threads, State state)
    {
        return
        [
            .. Enumerable.Range(0, threads.Count).Where(t => Current(threads, state, t) switch
            {
                null => false,
                Lock(var name) => !state.Holders.ContainsKey(name),
                _ => true,
            }),
        ];
    }

    /// <summary>The state after one atomic step of a thread. The given state is not changed.</summary>
    public static State Step(IReadOnlyList<IReadOnlyList<Instr>> threads, State state, int thread)
    {
        var (registers, shared, holders) = (state.Registers[thread], state.Shared, state.Holders);
        var next = state.Pcs[thread] + 1;
        switch (Current(threads, state, thread))
        {
            case Load(var register, var variable):
                registers = registers.SetItem(register, shared[variable]);
                break;
            case Store(var variable, var operand):
                shared = shared.SetItem(variable, Value(operand));
                break;
            case Assign(var register, var operand):
                registers = registers.SetItem(register, Value(operand));
                break;
            case Add(var register, var operand):
                registers = registers.SetItem(register, Value(register) + Value(operand));
                break;
            case Cas(var register, var variable, var expected, var replacement):
                var swap = shared[variable] == Value(expected);
                shared = swap ? shared.SetItem(variable, Value(replacement)) : shared;
                registers = registers.SetItem(register, swap ? 1 : 0);
                break;
            case Lock(var name):
                holders = holders.Add(name, thread);
                break;
            case Unlock(var name):
                if (!holders.Contains(KeyValuePair.Create(name, thread)))
                {
                    throw new ProgramException($"thread {thread} unlocks {name}, which it does not hold");
                }
                holders = holders.Remove(name);
                break;
            case Jump(var target):
                next = target;
                break;
            case JumpIf(var register, var comparison, var operand, var target) when Holds(Value(register), comparison, Value(operand)):
                next = target;
                break;
        }
        return new State(state.Pcs.SetItem(thread, next), state.Registers.SetItem(thread, registers), shared, holders);

        int Value(Operand operand) => operand switch
        {
            Lit(var value) => value,
            Reg(var name) => registers.GetValueOrDefault(name),
            _ => throw new ArgumentException($"not an operand: {operand}"),
        };
    }

    public static bool IsFinal(IReadOnlyList<IReadOnlyList<Instr>> threads, State state)
    {
        return threads.Index().All(thread => state.Pcs[thread.Index] == thread.Item.Count);
    }

    /// <summary>Runs a schedule from the initial state; each thread in it must be enabled.</summary>
    public static State Replay(
        IReadOnlyList<IReadOnlyList<Instr>> threads, IReadOnlyDictionary<string, int> shared, IReadOnlyList<int> schedule)
    {
        return schedule.Aggregate(InitialState(threads, shared), (state, thread) => Enabled(threads, state).Contains(thread)
            ? Step(threads, state, thread)
            : throw new ArgumentException($"thread {thread} cannot run now", nameof(schedule)));
    }

    /// <summary>An invariant: at most one thread is at a critical instruction.</summary>
    public static Predicate<State> MutualExclusion(IReadOnlyList<IReadOnlyList<Instr>> threads)
    {
        return state => Enumerable.Range(0, threads.Count).Count(t => Current(threads, state, t) is Critical) <= 1;
    }

    /// <summary>Visits every reachable state once and reports shortest schedules to problems.</summary>
    public static Report Explore(
        IReadOnlyList<IReadOnlyList<Instr>> threads,
        IReadOnlyDictionary<string, int> shared,
        Predicate<State>? invariant = null,
        int maxStates = 100_000)
    {
        Validate(threads, shared);
        var arrivals = new Dictionary<State, (State From, int Thread)?>();   // how each state was first reached
        var queue = new Queue<State>();
        var finals = new HashSet<State>();
        List<int>? violation = null, deadlock = null;

        Admit(InitialState(threads, shared), null);
        while (queue.TryDequeue(out var state))
        {
            foreach (var thread in Enabled(threads, state))
            {
                try
                {
                    var successor = Step(threads, state, thread);
                    if (!arrivals.ContainsKey(successor))
                    {
                        // checks maxStates, stores the arrival, looks for problems, adds to the queue
                        Admit(successor, (state, thread));
                    }
                }
                catch (ProgramException)
                {
                    violation ??= [.. ScheduleTo(state), thread];
                }
            }
        }
        return new Report(arrivals.Count, finals, violation, deadlock);

        void Admit(State state, (State From, int Thread)? arrival)
        {
            if (arrivals.Count == maxStates)
            {
                throw new StateSpaceTooLargeException(maxStates);
            }
            arrivals.Add(state, arrival);
            queue.Enqueue(state);
            if (violation is null && invariant?.Invoke(state) == false)
            {
                violation = ScheduleTo(state);
            }
            if (IsFinal(threads, state))
            {
                finals.Add(state);
            }
            else if (deadlock is null && Enabled(threads, state).Count == 0)
            {
                deadlock = ScheduleTo(state);
            }
        }

        // walks the arrivals back to the start
        List<int> ScheduleTo(State state)
        {
            var schedule = new List<int>();
            while (arrivals[state] is var (from, thread))
            {
                schedule.Add(thread);
                state = from;
            }
            schedule.Reverse();
            return schedule;
        }
    }

    /// <summary>The instruction a thread is at, or null when it has finished.</summary>
    private static Instr? Current(IReadOnlyList<IReadOnlyList<Instr>> threads, State state, int thread) =>
        state.Pcs[thread] < threads[thread].Count ? threads[thread][state.Pcs[thread]] : null;

    private static bool Holds(int a, Comparison comparison, int b) => comparison switch
    {
        Comparison.Equal => a == b,
        Comparison.NotEqual => a != b,
        Comparison.Less => a < b,
        Comparison.GreaterOrEqual => a >= b,
        _ => throw new ArgumentOutOfRangeException(nameof(comparison)),
    };
}

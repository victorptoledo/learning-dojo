using System.Diagnostics;
using Xunit;

namespace Dojo.Tests;

public class CheckerGradingTests
{
    private static readonly Instr[] Increment = [new Load("r", "x"), new Add("r", 1), new Store("x", "r")];
    private static readonly Instr[] LockedIncrement = [new Lock("m"), .. Increment, new Unlock("m")];
    private static readonly Instr[] CasIncrement =
    [
        new Load("old", "x"),
        new Assign("new", "old"),
        new Add("new", 1),
        new Cas("ok", "x", "old", "new"),
        new JumpIf("ok", Comparison.Equal, 0, 0),
    ];
    private static readonly Instr[] NaiveLock =
    [
        new Load("r", "busy"),
        new JumpIf("r", Comparison.NotEqual, 0, 0),
        new Store("busy", 1),
        new Critical(),
        new Store("busy", 0),
    ];

    private static Instr[] LocksInOrder(string first, string second) =>
        [new Lock(first), new Lock(second), new Critical(), new Unlock(second), new Unlock(first)];

    private static Instr[] Peterson(int me, int other) =>
    [
        new Store($"flag{me}", 1),
        new Store("turn", other),
        new Load("f", $"flag{other}"),
        new JumpIf("f", Comparison.Equal, 0, 6),
        new Load("t", "turn"),
        new JumpIf("t", Comparison.NotEqual, me, 2),
        new Critical(),
        new Store($"flag{me}", 0),
    ];

    private static Instr[] Additions(int count) => [.. Enumerable.Repeat(new Add("r", 1), count)];

    private static Dictionary<string, int> Zeros(params string[] variables) => variables.ToDictionary(name => name, _ => 0);

    // ---- instructions -----------------------------------------------------------------------

    [Fact]
    public void Initial_state_of_three_threads()
    {
        var state = Checker.InitialState([Increment, Increment, Increment], new Dictionary<string, int> { ["y"] = 7, ["x"] = 1 });
        Assert.Equal([0, 0, 0], state.Pcs);
        Assert.Equal([new("x", 1), new("y", 7)], state.Shared);
        Assert.Equal(0, state.Register(2, "r"));
        Assert.Empty(state.Holders);
    }

    [Fact]
    public void Load_add_store()
    {
        Instr[][] threads = [Increment];
        var before = Checker.Replay(threads, new Dictionary<string, int> { ["x"] = 41 }, [0, 0]);
        Assert.Equal((42, 41), (before.Register(0, "r"), before.Shared["x"]));
        var after = Checker.Step(threads, before, 0);
        Assert.Equal(42, after.Shared["x"]);
        Assert.True(Checker.IsFinal(threads, after));
    }

    [Fact]
    public void Operands_are_literals_or_registers()
    {
        Instr[][] threads =
        [
            [
                new Assign("a", 5), new Assign("b", "a"), new Add("b", "a"),
                new Store("x", "b"), new Store("y", -3), new Store("z", "never set"),
            ],
        ];
        var state = Checker.Replay(threads, new Dictionary<string, int> { ["x"] = 0, ["y"] = 0, ["z"] = 9 }, [0, 0, 0, 0, 0, 0]);
        Assert.Equal(10, state.Register(0, "b"));
        Assert.Equal([new("x", 10), new("y", -3), new("z", 0)], state.Shared);
    }

    [Fact]
    public void Cas_succeeds_and_fails()
    {
        Instr[][] threads = [[new Cas("ok", "x", 0, 9), new Cas("again", "x", 0, 5)]];
        var first = Checker.Replay(threads, Zeros("x"), [0]);
        Assert.Equal((9, 1), (first.Shared["x"], first.Register(0, "ok")));
        var second = Checker.Step(threads, first, 0);
        Assert.Equal((9, 0), (second.Shared["x"], second.Register(0, "again")));
    }

    [Theory]
    [InlineData(Comparison.Equal, 3, true)]
    [InlineData(Comparison.Equal, 4, false)]
    [InlineData(Comparison.NotEqual, 4, true)]
    [InlineData(Comparison.NotEqual, 3, false)]
    [InlineData(Comparison.Less, 4, true)]
    [InlineData(Comparison.Less, 3, false)]
    [InlineData(Comparison.GreaterOrEqual, 3, true)]
    [InlineData(Comparison.GreaterOrEqual, 4, false)]
    public void Conditional_jumps(Comparison comparison, int value, bool jumps)
    {
        Instr[][] threads = [[new Assign("r", 3), new JumpIf("r", comparison, value, 3), new Critical(), new Critical()]];
        Assert.Equal([jumps ? 3 : 2], Checker.Replay(threads, Zeros(), [0, 0]).Pcs);
    }

    [Fact]
    public void A_jump_compares_with_a_register_and_can_finish_the_thread()
    {
        Instr[][] threads = [[new Assign("a", 2), new Assign("b", 2), new JumpIf("a", Comparison.Equal, "b", 4), new Critical()]];
        Assert.True(Checker.IsFinal(threads, Checker.Replay(threads, Zeros(), [0, 0, 0])));
        Instr[][] jump = [[new Jump(2), new Critical()]];
        Assert.True(Checker.IsFinal(jump, Checker.Replay(jump, Zeros(), [0])));
    }

    [Fact]
    public void A_lock_blocks_other_threads_only_while_held()
    {
        Instr[][] threads = [[new Lock("m"), new Unlock("m")], [new Lock("m")]];
        var held = Checker.Replay(threads, Zeros(), [0]);
        Assert.Equal([new("m", 0)], held.Holders);
        Assert.Equal([0], Checker.Enabled(threads, held));
        var free = Checker.Step(threads, held, 0);
        Assert.Empty(free.Holders);
        Assert.Equal([1], Checker.Enabled(threads, free));
    }

    [Fact]
    public void Unlocking_a_lock_you_do_not_hold_is_an_error()
    {
        Instr[][] threads = [[new Lock("m")], [new Unlock("m")]];
        var start = Checker.InitialState(threads, Zeros());
        Assert.Throws<ProgramException>(() => Checker.Step(threads, start, 1));
        var held = Checker.Step(threads, start, 0);
        Assert.Throws<ProgramException>(() => Checker.Step(threads, held, 1));
    }

    [Fact]
    public void Step_does_not_change_the_given_state()
    {
        Instr[][] threads = [Increment];
        var start = Checker.InitialState(threads, new Dictionary<string, int> { ["x"] = 5 });
        var first = Checker.Step(threads, start, 0);
        Checker.Step(threads, first, 0);
        Assert.Equal([0], start.Pcs);
        Assert.Equal([1], first.Pcs);
        Assert.Equal(5, first.Register(0, "r"));
    }

    [Fact]
    public void Finished_threads_are_not_enabled()
    {
        Instr[][] threads = [[new Critical()], [new Critical(), new Critical()]];
        Assert.Equal([1], Checker.Enabled(threads, Checker.Replay(threads, Zeros(), [0])));
        Assert.Empty(Checker.Enabled(threads, Checker.Replay(threads, Zeros(), [0, 1, 1])));
    }

    [Fact]
    public void Replay_refuses_a_thread_that_cannot_run()
    {
        Instr[][] locks = [[new Lock("m")], [new Lock("m")]];
        Assert.ThrowsAny<ArgumentException>(() => Checker.Replay(locks, Zeros(), [0, 1]));
        Instr[][] single = [[new Critical()]];
        Assert.ThrowsAny<ArgumentException>(() => Checker.Replay(single, Zeros(), [0, 0]));
    }

    // ---- validate ---------------------------------------------------------------------------

    [Fact]
    public void Validate_names_the_bad_instruction()
    {
        Instr[] bad =
        [
            new Load("r", "nope"),
            new Store("nope", 1),
            new Cas("ok", "nope", 0, 1),
            new Jump(3),
            new Jump(-1),
            new JumpIf("r", Comparison.Equal, 0, 3),
        ];
        Assert.All(bad, instr =>
        {
            Instr[][] threads = [[new Critical()], [new Critical(), instr]];
            var error = Assert.ThrowsAny<ArgumentException>(() => Checker.Validate(threads, Zeros("x")));
            Assert.StartsWith("thread 1, instruction 1: ", error.Message);
            Assert.ThrowsAny<ArgumentException>(() => Checker.Explore(threads, Zeros("x")));
        });
    }

    [Fact]
    public void Validate_accepts_good_programs() =>
        Checker.Validate([Increment, CasIncrement, NaiveLock, [new Jump(1)]], Zeros("x", "busy"));

    // ---- explore ----------------------------------------------------------------------------

    [Fact]
    public void Lost_update()
    {
        var report = Checker.Explore([Increment, Increment], Zeros("x"));
        Assert.Equal([1, 2], report.FinalValues("x").Order());
        Assert.Null(report.Violation);
        Assert.Null(report.Deadlock);
    }

    [Fact]
    public void A_lock_or_a_cas_loop_fixes_the_lost_update()
    {
        foreach (var thread in new[] { LockedIncrement, CasIncrement })
        {
            var report = Checker.Explore([thread, thread, thread], Zeros("x"));
            Assert.Equal([3], report.FinalValues("x"));
            Assert.Null(report.Violation);
            Assert.Null(report.Deadlock);
        }
    }

    [Fact]
    public void Locks_in_opposite_orders_deadlock()
    {
        Instr[][] threads = [LocksInOrder("a", "b"), LocksInOrder("b", "a")];
        var report = Checker.Explore(threads, Zeros());
        Assert.NotNull(report.Deadlock);
        Assert.Equal(2, report.Deadlock.Count);
        var stuck = Checker.Replay(threads, Zeros(), report.Deadlock);
        Assert.Empty(Checker.Enabled(threads, stuck));
        Assert.False(Checker.IsFinal(threads, stuck));
        Assert.Null(report.Violation);
        Assert.Single(report.Finals);
    }

    [Fact]
    public void Lock_ordering_removes_the_deadlock()
    {
        Instr[][] threads = [LocksInOrder("a", "b"), LocksInOrder("a", "b")];
        var report = Checker.Explore(threads, Zeros(), Checker.MutualExclusion(threads));
        Assert.Null(report.Deadlock);
        Assert.Null(report.Violation);
        Assert.Single(report.Finals);
    }

    [Fact]
    public void A_thread_waiting_for_its_own_lock_deadlocks()
    {
        Instr[][] threads = [[new Lock("m"), new Lock("m")]];
        Assert.Equal([0], Checker.Explore(threads, Zeros()).Deadlock);
    }

    [Fact]
    public void A_naive_flag_lock_breaks_mutual_exclusion()
    {
        Instr[][] threads = [NaiveLock, NaiveLock];
        var invariant = Checker.MutualExclusion(threads);
        var report = Checker.Explore(threads, Zeros("busy"), invariant);
        Assert.NotNull(report.Violation);
        Assert.Equal(6, report.Violation.Count);
        Assert.False(invariant(Checker.Replay(threads, Zeros("busy"), report.Violation)));
    }

    [Fact]
    public void Peterson_keeps_mutual_exclusion_without_deadlock()
    {
        Instr[][] threads = [Peterson(0, 1), Peterson(1, 0)];
        var report = Checker.Explore(threads, Zeros("flag0", "flag1", "turn"), Checker.MutualExclusion(threads));
        Assert.Null(report.Violation);
        Assert.Null(report.Deadlock);
        Assert.Equal([0], report.FinalValues("flag0"));
    }

    [Fact]
    public void Mutual_exclusion_counts_threads_at_a_critical_instruction()
    {
        Instr[][] threads = [[new Critical()], [new Critical()], [new Store("x", 1)]];
        var both = Checker.InitialState(threads, Zeros("x"));
        Assert.False(Checker.MutualExclusion(threads)(both));
        Assert.True(Checker.MutualExclusion(threads)(Checker.Step(threads, both, 0)));
    }

    [Fact]
    public void The_reported_schedule_is_a_shortest_one()
    {
        // thread 0 sets x after 20 steps; thread 1 sets it at once
        Instr[][] threads = [[.. Additions(20), new Store("x", 1)], [new Store("x", 1)]];
        Assert.Equal([1], Checker.Explore(threads, Zeros("x"), state => state.Shared["x"] == 0).Violation);
    }

    [Fact]
    public void A_program_error_is_a_violation_with_its_schedule()
    {
        Instr[][] threads = [[new Critical(), new Critical()], [new Lock("m"), new Critical(), new Unlock("n")]];
        Assert.Equal([1, 1, 1], Checker.Explore(threads, Zeros()).Violation);
        Assert.Throws<ProgramException>(() => Checker.Replay(threads, Zeros(), [1, 1, 1]));
    }

    [Fact]
    public void Exploration_goes_on_after_a_violation()
    {
        var report = Checker.Explore([Increment, Increment], Zeros("x"), state => state.Shared["x"] != 1);
        Assert.Equal(3, report.Violation?.Count);
        Assert.Equal([1, 2], report.FinalValues("x").Order());
    }

    [Fact]
    public void The_initial_state_can_break_the_invariant()
    {
        var violation = Checker.Explore([Increment], Zeros("x"), _ => false).Violation;
        Assert.NotNull(violation);
        Assert.Empty(violation);
    }

    [Theory]
    [InlineData(1, 7, 8)]
    [InlineData(2, 5, 36)]
    [InlineData(3, 4, 125)]
    [InlineData(5, 3, 1024)]
    public void Repeated_states_are_merged(int threads, int steps, int states)
    {
        var report = Checker.Explore([.. Enumerable.Repeat(Additions(steps), threads)], Zeros());
        Assert.Equal(states, report.States);
        Assert.Single(report.Finals);
    }

    [Fact]
    public void A_deep_program()
    {
        Instr[] loop = [new Load("i", "n"), new Add("i", 1), new Store("n", "i"), new JumpIf("i", Comparison.Less, 3000, 0)];
        var report = Checker.Explore([loop], Zeros("n"));
        Assert.Equal(12_001, report.States);
        Assert.Equal([3000], report.FinalValues("n"));
    }

    [Fact]
    public void Sixteen_thousand_states_in_a_few_seconds()
    {
        var watch = Stopwatch.StartNew();
        Assert.Equal(15_625, Checker.Explore([.. Enumerable.Repeat(Additions(4), 6)], Zeros()).States);
        Assert.InRange(watch.Elapsed.TotalSeconds, 0, 10);
    }

    [Fact]
    public void The_limit_stops_a_state_explosion()
    {
        var watch = Stopwatch.StartNew();
        Instr[][] explosion = [.. Enumerable.Repeat(Additions(10), 8)];
        Assert.Throws<StateSpaceTooLargeException>(() => Checker.Explore(explosion, Zeros(), maxStates: 5_000));
        Assert.InRange(watch.Elapsed.TotalSeconds, 0, 10);
        Instr[][] sixteen = [Additions(3), Additions(3)];
        Assert.Equal(16, Checker.Explore(sixteen, Zeros(), maxStates: 16).States);
        Assert.Throws<StateSpaceTooLargeException>(() => Checker.Explore(sixteen, Zeros(), maxStates: 15));
    }
}

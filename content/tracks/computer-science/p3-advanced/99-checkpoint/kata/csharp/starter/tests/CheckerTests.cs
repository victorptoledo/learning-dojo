using Xunit;

namespace Dojo.Tests;

public class CheckerTests
{
    private static readonly Instr[] Increment = [new Load("r", "x"), new Add("r", 1), new Store("x", "r")];
    private static readonly Instr[][] Threads = [Increment, Increment];

    [Fact]
    public void One_step_of_one_thread()
    {
        var start = Checker.InitialState(Threads, new Dictionary<string, int> { ["x"] = 7 });
        var after = Checker.Step(Threads, start, 1);
        Assert.Equal([0, 1], after.Pcs);
        Assert.Equal(7, after.Register(1, "r"));
        Assert.Equal([0, 0], start.Pcs);
        Assert.Equal([0, 1], Checker.Enabled(Threads, after));
    }

    [Fact]
    public void Count_plus_plus_loses_updates()
    {
        var report = Checker.Explore(Threads, new Dictionary<string, int> { ["x"] = 0 });
        Assert.Equal([1, 2], report.FinalValues("x").Order());
        Assert.Null(report.Deadlock);
    }
}

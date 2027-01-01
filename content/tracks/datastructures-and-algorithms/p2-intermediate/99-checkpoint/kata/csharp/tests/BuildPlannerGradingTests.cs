using Xunit;

namespace Dojo.Tests;

public class BuildPlannerGradingTests
{
    private const double Seconds = 5;
    private const int Size = 200_000;

    private static readonly string[] Names = [.. Enumerable.Range(0, Size).Select(i => $"t{i:D6}")];

    private sealed record Spec(string Name, int Duration, string[] Deps)
    {
        public override string ToString() => $"{Name}({Duration}) <- [{string.Join(' ', Deps)}]";
    }

    private static BuildPlanner Planner(Spec[] specs)
    {
        var plan = new BuildPlanner();
        foreach (var (name, duration, deps) in specs)
        {
            plan.AddTask(name, duration, deps);
        }
        return plan;
    }

    /// <summary>In an acyclic graph, every task only depends on tasks created before it.</summary>
    private static Spec[] RandomSpecs(Random random, int size, bool acyclic)
    {
        string[] names = [.. "abcdefghi".Take(size).Select(letter => $"t{letter}")];
        random.Shuffle(names); // the creation order differs from the name order
        Spec[] specs = [.. names.Select((name, i) => new Spec(name, random.Next(10),
            [.. names.Where((other, j) => other != name && (!acyclic || j < i) && random.Next(3) == 0)]))];
        random.Shuffle(specs); // a dependency may be added later
        return specs;
    }

    // ---- slow references ----

    private static List<string>? SlowOrder(Spec[] specs)
    {
        var placed = new List<string>();
        while (placed.Count < specs.Length)
        {
            var next = specs.Where(s => !placed.Contains(s.Name) && s.Deps.All(placed.Contains)).Min(s => s.Name);
            if (next is null)
            {
                return null;
            }
            placed.Add(next);
        }
        return placed;
    }

    private static long SlowFinish(Spec[] specs, string name)
    {
        var spec = specs.Single(s => s.Name == name);
        return spec.Duration + spec.Deps.Select(dep => SlowFinish(specs, dep)).DefaultIfEmpty(0).Max();
    }

    private static List<string> SlowCriticalPath(Spec[] specs)
    {
        var path = new List<string>();
        IEnumerable<string> candidates = specs.Select(s => s.Name);
        while (candidates.Any())
        {
            path.Insert(0, candidates.OrderByDescending(name => SlowFinish(specs, name)).ThenBy(name => name).First());
            candidates = specs.Single(s => s.Name == path[0]).Deps;
        }
        return path;
    }

    private static IEnumerable<string> SlowAffected(Spec[] specs, string task)
    {
        var found = new HashSet<string> { task };
        foreach (var _ in specs)
        {
            found.UnionWith(specs.Where(s => s.Deps.Any(found.Contains)).Select(s => s.Name).ToList());
        }
        return found.Where(name => name != task).Order();
    }

    // ---- small random graphs ----

    [Fact]
    public void Acyclic_graphs_match_the_slow_references()
    {
        var random = new Random(31);
        for (var round = 0; round < 300; round++)
        {
            var specs = RandomSpecs(random, random.Next(1, 10), acyclic: true);
            var plan = Planner(specs);
            Assert.Equal(SlowOrder(specs), plan.Order());
            Assert.Null(plan.FindCycle());
            Assert.All(specs, spec =>
            {
                Assert.Equal(SlowFinish(specs, spec.Name), plan.EarliestFinish(spec.Name));
                Assert.Equal(SlowAffected(specs, spec.Name), plan.AffectedBy(spec.Name));
            });
            Assert.Equal(specs.Max(spec => SlowFinish(specs, spec.Name)), plan.TotalTime());
            Assert.Equal(SlowCriticalPath(specs), plan.CriticalPath());
        }
    }

    [Fact]
    public void Cycles_are_found_and_block_the_other_answers()
    {
        var random = new Random(32);
        var cyclic = 0;
        for (var round = 0; round < 300; round++)
        {
            var specs = RandomSpecs(random, random.Next(2, 9), acyclic: false);
            var plan = Planner(specs);
            var cycle = plan.FindCycle();
            if (SlowOrder(specs) is not null)
            {
                Assert.Null(cycle);
                continue;
            }
            cyclic++;
            Assert.NotNull(cycle);
            Assert.True(cycle.Count >= 3, "a cycle needs at least two tasks");
            Assert.Equal(cycle[0], cycle[^1]);
            Assert.All(cycle.Zip(cycle.Skip(1)), step =>
                Assert.Contains(step.Second, specs.Single(s => s.Name == step.First).Deps));
            var first = specs[0].Name;
            Assert.Throws<InvalidOperationException>(() => plan.Order());
            Assert.Throws<InvalidOperationException>(() => plan.TotalTime());
            Assert.Throws<InvalidOperationException>(() => plan.CriticalPath());
            Assert.Throws<InvalidOperationException>(() => plan.EarliestFinish(first));
            Assert.Equal(SlowAffected(specs, first), plan.AffectedBy(first)); // a cycle does not matter here
        }
        Assert.True(cyclic > 50, "the generator should produce cycles");
    }

    [Fact]
    public void Bad_input_and_unknown_tasks()
    {
        var plan = new BuildPlanner();
        Assert.ThrowsAny<ArgumentException>(() => plan.AddTask(" ", 1));
        Assert.ThrowsAny<ArgumentException>(() => plan.AddTask(null!, 1));
        Assert.ThrowsAny<ArgumentException>(() => plan.AddTask("a", -1));
        Assert.ThrowsAny<ArgumentException>(() => plan.AddTask("a", 1, "a"));
        Assert.Empty(plan.Order());
        Assert.Equal(0, plan.TotalTime());
        Assert.Empty(plan.CriticalPath());
        plan.AddTask("a", 1, "b", "b");
        Assert.ThrowsAny<ArgumentException>(() => plan.AddTask("a", 1));
        Assert.Throws<InvalidOperationException>(() => plan.Order()); // b is not known yet
        Assert.Throws<InvalidOperationException>(() => plan.FindCycle());
        plan.AddTask("b", 2);
        Assert.Equal(["b", "a"], plan.Order()); // the answer changes after AddTask
        Assert.Equal(3, plan.EarliestFinish("a"));
        Assert.ThrowsAny<ArgumentException>(() => plan.EarliestFinish("zzz"));
        Assert.ThrowsAny<ArgumentException>(() => plan.AffectedBy("zzz"));
    }

    [Fact]
    public void Names_are_compared_by_their_characters_not_by_the_culture()
    {
        var plan = new BuildPlanner();
        foreach (var name in new[] { "a", "B", "b", "A" })
        {
            plan.AddTask(name, 1);
        }
        Assert.Equal(["A", "B", "a", "b"], plan.Order());
        Assert.Equal(["A"], plan.CriticalPath());
    }

    // ---- large builds ----

    [Fact]
    public void A_long_chain_added_backwards() => Limit.Within(Seconds, () =>
    {
        var plan = new BuildPlanner();
        for (var i = Size - 1; i >= 0; i--)
        {
            plan.AddTask(Names[i], 1, Names[Math.Max(i - 1, 0)..i]);
        }
        Assert.Equal(Names, plan.Order());
        Assert.Null(plan.FindCycle());
        Assert.Equal(Size, plan.EarliestFinish(Names[^1]));
        Assert.Equal(Size, plan.TotalTime());
        Assert.Equal(Size, plan.CriticalPath().Count);
        Assert.Equal(Size - 1, plan.AffectedBy(Names[0]).Count);
    });

    [Fact]
    public void A_long_cycle_does_not_overflow_the_stack() => Limit.Within(Seconds, () =>
    {
        var plan = new BuildPlanner();
        for (var i = 0; i < Size; i++)
        {
            plan.AddTask(Names[i], 1, Names[(i + 1) % Size]);
        }
        Assert.Equal(Size + 1, plan.FindCycle()?.Count);
        Assert.Throws<InvalidOperationException>(() => plan.Order());
    });

    [Fact]
    public void A_ladder_needs_memoised_finish_times() => Limit.Within(Seconds, () =>
    {
        var plan = new BuildPlanner();
        for (var i = 0; i < Size; i++)
        {
            plan.AddTask(Names[i], i % 3, Names[Math.Max(i - 2, 0)..i]);
        }
        var expected = Enumerable.Range(0, Size).Sum(i => i % 3);
        Assert.Equal(expected, plan.EarliestFinish(Names[^1]));
        Assert.Equal(expected, plan.TotalTime());
    });

    [Fact]
    public void A_wide_build_is_ordered_quickly()
    {
        var random = new Random(33);
        int[] parents = [.. Enumerable.Range(0, Size).Select(i => random.Next(i))];
        Limit.Within(Seconds, () =>
        {
            var plan = new BuildPlanner();
            for (var i = 0; i < Size; i++)
            {
                plan.AddTask(Names[i], 5, i == 0 ? [] : [Names[parents[i]]]);
            }
            var position = plan.Order().Select((name, at) => (name, at)).ToDictionary(x => x.name, x => x.at);
            Assert.Equal(Size, position.Count);
            Assert.True(Enumerable.Range(1, Size - 1).All(i => position[Names[parents[i]]] < position[Names[i]]));
            Assert.Equal(Size - 1, plan.AffectedBy(Names[0]).Count);
        });
    }
}

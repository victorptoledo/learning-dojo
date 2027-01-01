namespace Dojo;

/// <summary>Orders build tasks, finds cycles, and computes finish times and the critical path.</summary>
public sealed class BuildPlanner
{
    private readonly Dictionary<string, BuildTask> tasks = [];
    private Analysis? cached;

    /// <summary>Adds a task; its dependencies may be added later.</summary>
    public void AddTask(string name, int duration, params IEnumerable<string> dependsOn)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(name);
        ArgumentOutOfRangeException.ThrowIfNegative(duration);
        string[] unique = [.. dependsOn.Distinct()];
        if (unique.Contains(name))
        {
            throw new ArgumentException($"{name} depends on itself");
        }
        if (!tasks.TryAdd(name, new BuildTask(duration, unique)))
        {
            throw new ArgumentException($"duplicate task {name}");
        }
        cached = null;
    }

    /// <summary>Every task after its dependencies, the alphabetically smallest ready one first.</summary>
    public IReadOnlyList<string> Order()
    {
        return Acyclic().Order;
    }

    /// <summary>One cycle, which starts and ends with the same task, or null.</summary>
    public IReadOnlyList<string>? FindCycle()
    {
        Analyse(); // checks that every dependency is known
        var done = new HashSet<string>();
        var path = new List<string>();
        var position = new Dictionary<string, int>(); // of the tasks in the current path
        var next = new Stack<int>(); // for each of them, the index of the dependency to try next
        foreach (var start in tasks.Keys.Where(name => !done.Contains(name)))
        {
            Enter(start);
            while (path.Count > 0)
            {
                var current = path[^1];
                var i = next.Pop();
                if (i == tasks[current].DependsOn.Length)
                {
                    path.RemoveAt(path.Count - 1);
                    position.Remove(current);
                    done.Add(current);
                    continue;
                }
                next.Push(i + 1);
                var dependency = tasks[current].DependsOn[i];
                if (position.TryGetValue(dependency, out var at))
                {
                    return [.. path[at..], dependency];
                }
                if (!done.Contains(dependency))
                {
                    Enter(dependency);
                }
            }
        }
        return null;

        void Enter(string name)
        {
            position[name] = path.Count;
            path.Add(name);
            next.Push(0);
        }
    }

    /// <summary>When the task ends if everything independent runs in parallel.</summary>
    public long EarliestFinish(string task)
    {
        Require(task);
        return Acyclic().Finish[task];
    }

    /// <summary>The latest finish of any task.</summary>
    public long TotalTime()
    {
        return Acyclic().Finish.Values.DefaultIfEmpty(0).Max();
    }

    /// <summary>The chain of tasks that sets the total time, first task first.</summary>
    public IReadOnlyList<string> CriticalPath()
    {
        var finish = Acyclic().Finish;
        var path = new List<string>();
        var current = Latest(tasks.Keys);
        while (current is not null)
        {
            path.Add(current);
            current = Latest(tasks[current].DependsOn);
        }
        path.Reverse();
        return path;

        string? Latest(IEnumerable<string> names)
        {
            string? best = null;
            foreach (var name in names)
            {
                var later = best is null ? 1 : finish[name].CompareTo(finish[best]);
                if (later > 0 || (later == 0 && string.CompareOrdinal(name, best) < 0))
                {
                    best = name;
                }
            }
            return best;
        }
    }

    /// <summary>Every task that depends on this one, directly or not, sorted by name.</summary>
    public IReadOnlyList<string> AffectedBy(string task)
    {
        Require(task);
        var dependents = Analyse().Dependents;
        var seen = new HashSet<string> { task };
        var queue = new Queue<string>(seen);
        while (queue.TryDequeue(out var name))
        {
            foreach (var dependent in dependents[name].Where(seen.Add))
            {
                queue.Enqueue(dependent);
            }
        }
        seen.Remove(task);
        return [.. seen.Order(StringComparer.Ordinal)];
    }

    private void Require(string task)
    {
        if (!tasks.ContainsKey(task))
        {
            throw new ArgumentException($"unknown task {task}");
        }
    }

    private Analysis Acyclic()
    {
        var analysis = Analyse();
        return analysis.Order.Count == tasks.Count
            ? analysis
            : throw new InvalidOperationException("the tasks have a cycle");
    }

    private Analysis Analyse()
    {
        if (cached is not null)
        {
            return cached;
        }
        var dependents = tasks.Keys.ToDictionary(name => name, _ => new List<string>());
        var waiting = new Dictionary<string, int>();
        var ready = new PriorityQueue<string, string>(StringComparer.Ordinal);
        foreach (var (name, task) in tasks)
        {
            foreach (var dependency in task.DependsOn)
            {
                if (!dependents.TryGetValue(dependency, out var others))
                {
                    throw new InvalidOperationException($"{name} depends on the unknown task {dependency}");
                }
                others.Add(name);
            }
            waiting[name] = task.DependsOn.Length;
            if (task.DependsOn.Length == 0)
            {
                ready.Enqueue(name, name);
            }
        }
        var order = new List<string>(tasks.Count);
        var finish = new Dictionary<string, long>();
        while (ready.TryDequeue(out var name, out _))
        {
            var (duration, dependsOn) = tasks[name];
            finish[name] = dependsOn.Select(dependency => finish[dependency]).DefaultIfEmpty(0).Max() + duration;
            order.Add(name);
            foreach (var dependent in dependents[name])
            {
                if (--waiting[dependent] == 0)
                {
                    ready.Enqueue(dependent, dependent);
                }
            }
        }
        return cached = new Analysis(dependents, order, finish);
    }

    private sealed record BuildTask(int Duration, string[] DependsOn);

    /// <summary>Everything derived from the tasks, computed once until the next AddTask.</summary>
    private sealed record Analysis(
        Dictionary<string, List<string>> Dependents, List<string> Order, Dictionary<string, long> Finish);
}

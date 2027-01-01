namespace Dojo;

/// <summary>Orders build tasks, finds cycles, and computes finish times and the critical path.</summary>
public sealed class BuildPlanner
{
    /// <summary>Adds a task; its dependencies may be added later.</summary>
    public void AddTask(string name, int duration, params IEnumerable<string> dependsOn)
    {
        throw new NotImplementedException("todo add task");
    }

    /// <summary>Every task after its dependencies, the alphabetically smallest ready one first.</summary>
    public IReadOnlyList<string> Order()
    {
        throw new NotImplementedException("todo order");
    }

    /// <summary>One cycle, which starts and ends with the same task, or null.</summary>
    public IReadOnlyList<string>? FindCycle()
    {
        throw new NotImplementedException("todo find cycle");
    }

    /// <summary>When the task ends if everything independent runs in parallel.</summary>
    public long EarliestFinish(string task)
    {
        throw new NotImplementedException("todo earliest finish");
    }

    /// <summary>The latest finish of any task.</summary>
    public long TotalTime()
    {
        throw new NotImplementedException("todo total time");
    }

    /// <summary>The chain of tasks that sets the total time, first task first.</summary>
    public IReadOnlyList<string> CriticalPath()
    {
        throw new NotImplementedException("todo critical path");
    }

    /// <summary>Every task that depends on this one, directly or not, sorted by name.</summary>
    public IReadOnlyList<string> AffectedBy(string task)
    {
        throw new NotImplementedException("todo affected by");
    }
}

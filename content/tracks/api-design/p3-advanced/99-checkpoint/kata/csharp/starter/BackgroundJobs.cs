namespace Dojo;

/// <summary>
/// Work that happens after the request has been answered. Written for you. In a real service a
/// worker pool would pick jobs up; here the tests call RunDueAsync() to let the background work
/// run, and move the ticker forward to make delayed jobs due.
/// </summary>
public sealed class BackgroundJobs(Ticker ticker)
{
    private readonly Lock gate = new();
    private readonly PriorityQueue<Func<Task>, (DateTimeOffset Due, int Order)> jobs = new();
    private int order;

    /// <summary>Runs the task as soon as the workers get to it.</summary>
    public void Submit(Func<Task> task) => Schedule(TimeSpan.Zero, task);

    /// <summary>Runs the task once this much time has passed on the ticker.</summary>
    public void Schedule(TimeSpan delay, Func<Task> task)
    {
        lock (gate)
        {
            jobs.Enqueue(task, (ticker.Now + delay, order++));
        }
    }

    /// <summary>
    /// Runs every job that is due, earliest first, including the jobs they schedule that are
    /// already due, and returns how many ran.
    /// </summary>
    public async Task<int> RunDueAsync()
    {
        var ran = 0;
        while (TakeDue() is { } task)
        {
            await task();
            ran++;
        }

        return ran;
    }

    private Func<Task>? TakeDue()
    {
        lock (gate)
        {
            return jobs.TryPeek(out _, out var next) && next.Due <= ticker.Now ? jobs.Dequeue() : null;
        }
    }
}

using Xunit;

namespace Dojo.Tests;

internal static class Limit
{
    /// <summary>Runs the work and fails, without waiting for the end, when it takes longer than this.</summary>
    public static void Within(double seconds, Action work)
    {
        var task = Task.Run(work);
        var finished = ((IAsyncResult)task).AsyncWaitHandle.WaitOne(TimeSpan.FromSeconds(seconds));
        Assert.True(finished, $"still running after {seconds} s: is this algorithm fast enough?");
        task.GetAwaiter().GetResult(); // rethrows a failed assertion
    }
}

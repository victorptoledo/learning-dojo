using Xunit;

namespace Dojo.Tests;

public class LoadSheddingQueueTests
{
    [Fact]
    public void Critical_jobs_are_served_before_sheddable_ones()
    {
        var queue = new LoadSheddingQueue(10, 8, TimeSpan.FromSeconds(5), new FakeClock());
        queue.Offer("prefetch", Priority.Sheddable);
        queue.Offer("checkout", Priority.Critical);
        Assert.Equal("checkout", queue.Poll());
        Assert.Equal("prefetch", queue.Poll());
    }
}

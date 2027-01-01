using Xunit;

namespace Dojo.Tests;

public class LeaseTests
{
    [Fact]
    public void The_first_lease_gets_token_one_and_blocks_others()
    {
        var leases = new LeaseManager(TimeSpan.FromSeconds(10), new FakeClock());
        Assert.Equal(1, leases.TryAcquire("worker-a")?.Token);
        Assert.Null(leases.TryAcquire("worker-b"));
    }
}

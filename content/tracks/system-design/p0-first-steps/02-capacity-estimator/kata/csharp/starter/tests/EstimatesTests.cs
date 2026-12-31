using Xunit;

namespace Dojo.Tests;

public class EstimatesTests
{
    [Fact]
    public void Ten_million_users_with_twenty_requests_a_day()
    {
        Assert.Equal(2315, Estimates.RequestsPerSecond(10_000_000, 20));
    }

    [Fact]
    public void Two_replicas_at_99_percent()
    {
        Assert.Equal(0.9999, Availability.Parallel(0.99, 2), 1e-12);
    }
}

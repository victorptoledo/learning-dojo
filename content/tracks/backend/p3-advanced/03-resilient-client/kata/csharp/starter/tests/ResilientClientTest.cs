using Xunit;

namespace Dojo.Tests;

public sealed class ResilientClientTest
{
    [Fact]
    public async Task AWorkingCallIsReturned()
    {
        var client = new ResilientClient(
            new RetryPolicy(3, TimeSpan.FromMilliseconds(10), 2, TimeSpan.FromSeconds(1)),
            new CircuitBreaker(5, TimeSpan.FromSeconds(10), TimeProvider.System),
            _ => Task.CompletedTask);
        Assert.Equal("pong", await client.ExecuteAsync(() => Task.FromResult("pong")));
    }
}

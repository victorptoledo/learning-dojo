using Xunit;

namespace Dojo.Tests;

public class EventWindowTests
{
    [Fact]
    public void The_example_of_the_readme()
    {
        var window = new EventWindow(1_000);
        window.Record(100, "ada", 30);
        window.Record(400, "bob", 90);
        window.Record(900, "ada", 50);
        Assert.Equal(3, window.Count);
        Assert.Equal(2, window.DistinctUsers);
        Assert.Equal(90, window.MaxLatency);
        window.AdvanceTo(1_400);
        Assert.Equal(1, window.Count);
        Assert.Equal(50, window.MaxLatency);
    }
}

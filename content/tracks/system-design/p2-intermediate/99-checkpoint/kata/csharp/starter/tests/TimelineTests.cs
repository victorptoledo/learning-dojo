using Xunit;

namespace Dojo.Tests;

public class TimelineTests
{
    [Fact]
    public void A_follower_sees_a_new_post()
    {
        var timelines = new TimelineService(1000, 800, new FakeClock());
        timelines.Follow("ada", "linus");
        var post = timelines.Post("linus");
        Assert.Equal([post], timelines.Timeline("ada", 20));
    }
}

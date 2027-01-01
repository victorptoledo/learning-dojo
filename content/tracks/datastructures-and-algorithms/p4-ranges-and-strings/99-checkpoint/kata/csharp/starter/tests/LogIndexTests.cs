using Xunit;

namespace Dojo.Tests;

public class LogIndexTests
{
    [Fact]
    public void The_example_of_the_readme()
    {
        var log = new LogIndex();
        log.Watch("ERROR");
        log.Append("09:00 INFO start");
        log.Append("09:01 ERROR disk ERROR retry");
        log.Append("09:02 INFO ok");
        log.Append("09:03 ERROR net");
        log.Watch("aa");
        Assert.Equal(4, log.Append("aaaa"));
        Assert.Equal(3, log.Count("ERROR", 0, 5));
        Assert.Equal(3, log.Count("aa", 0, 5));
        Assert.Equal(1, log.FirstLineWith("ERROR", 0));
        Assert.Equal(3, log.FirstLineWith("ERROR", 2));
        Assert.Equal(1, log.BusiestLine("ERROR", 0, 5));
        log[1] = "09:01 INFO fixed";
        Assert.Equal(1, log.Count("ERROR", 0, 5));
        Assert.Equal(3, log.BusiestLine("ERROR", 0, 5));
        Assert.Equal(-1, log.FirstLineWith("ERROR", 4));
    }

    [Fact]
    public void Questions_need_a_watched_pattern()
    {
        var log = new LogIndex();
        log.Append("x");
        Assert.ThrowsAny<ArgumentException>(() => log.Count("x", 0, 1));
    }
}

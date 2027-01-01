using Xunit;

namespace Dojo.Tests;

public class TimelineGradingTests
{
    private readonly FakeClock clock = new();

    private TimelineService Service(int threshold, params (string Follower, string Followee)[] follows)
    {
        var timelines = new TimelineService(threshold, 100, clock);
        foreach (var (follower, followee) in follows)
        {
            timelines.Follow(follower, followee);
        }
        return timelines;
    }

    private Post Later(TimelineService timelines, string author)
    {
        clock.Advance(TimeSpan.FromSeconds(1));
        return timelines.Post(author);
    }

    [Fact]
    public void A_normal_post_is_pushed_once_per_follower()
    {
        var timelines = Service(10, ("ada", "linus"), ("grace", "linus"));
        var post = Later(timelines, "linus");
        Assert.Equal(new Post(1, "linus", clock.GetUtcNow()), post);
        Assert.Equal(2, timelines.InboxWrites);
        Assert.Equal([post], timelines.Timeline("ada", 10));
        Assert.Equal([post], timelines.Timeline("grace", 10));
        Assert.Empty(timelines.Timeline("linus", 10));
    }

    [Fact]
    public void A_celebrity_post_is_pulled_not_pushed()
    {
        var timelines = Service(3, [.. Enumerable.Range(0, 500).Select(i => ($"fan{i}", "star"))]);
        var post = Later(timelines, "star");
        Assert.True(timelines.InboxWrites == 0, "a celebrity post must not fan out");
        Assert.Equal([post], timelines.Timeline("fan7", 10));
        Assert.Equal([post], timelines.Timeline("fan499", 10));
    }

    [Fact]
    public void Pushed_and_pulled_posts_are_merged_newest_first()
    {
        var timelines = Service(2, ("ada", "star"), ("bob", "star"), ("ada", "linus"));
        var p1 = Later(timelines, "linus");
        var p2 = Later(timelines, "star");
        var p3 = Later(timelines, "linus");
        var p4 = Later(timelines, "star");
        Assert.Equal([p4, p3, p2, p1], timelines.Timeline("ada", 10));
        Assert.Equal([p4, p3], timelines.Timeline("ada", 2));
        Assert.Empty(timelines.Timeline("ada", 0));
    }

    [Fact]
    public void Posts_at_the_same_instant_are_ordered_by_id()
    {
        var timelines = Service(2, ("ada", "star"), ("bob", "star"), ("ada", "linus"));
        var a = timelines.Post("linus");
        var b = timelines.Post("star");
        var c = timelines.Post("linus");
        Assert.Equal([c, b, a], timelines.Timeline("ada", 10));
    }

    [Fact]
    public void Unfollowing_hides_pushed_and_pulled_posts_at_read_time()
    {
        var timelines = Service(2, ("ada", "star"), ("bob", "star"), ("ada", "linus"));
        Later(timelines, "linus");
        Later(timelines, "star");
        var writes = timelines.InboxWrites;
        timelines.Unfollow("ada", "linus");
        timelines.Unfollow("ada", "star");
        Assert.Empty(timelines.Timeline("ada", 10));
        Assert.True(writes == timelines.InboxWrites, "unfollowing rewrites nothing");
        timelines.Follow("ada", "linus");
        Assert.Single(timelines.Timeline("ada", 10));
    }

    [Fact]
    public void Inboxes_keep_only_the_newest_posts()
    {
        var timelines = new TimelineService(10, 3, clock);
        timelines.Follow("ada", "linus");
        for (var i = 0; i < 5; i++)
        {
            Later(timelines, "linus");
        }
        Assert.Equal([5, 4, 3], timelines.Timeline("ada", 10).Select(post => post.Id));
    }

    [Fact]
    public void An_author_crossing_the_threshold_appears_once_per_post()
    {
        var timelines = Service(3, ("ada", "rising"), ("bob", "rising"));
        var before = Later(timelines, "rising");
        timelines.Follow("cid", "rising");
        var after = Later(timelines, "rising");
        Assert.True(timelines.InboxWrites == 2, "only the first post was pushed");
        Assert.Equal([after, before], timelines.Timeline("ada", 10));
        Assert.Equal([after], timelines.Timeline("cid", 10));
        timelines.Unfollow("cid", "rising");
        timelines.Unfollow("bob", "rising");
        var last = Later(timelines, "rising");
        Assert.Equal([last, after, before], timelines.Timeline("ada", 10));
    }

    [Fact]
    public void Following_does_not_backfill_pushed_posts_but_shows_pulled_ones()
    {
        var timelines = Service(2, ("x", "star"), ("y", "star"));
        Later(timelines, "quiet");
        var starPost = Later(timelines, "star");
        timelines.Follow("ada", "quiet");
        timelines.Follow("ada", "star");
        Assert.Equal([starPost], timelines.Timeline("ada", 10));
    }

    [Fact]
    public void The_pull_reads_the_newest_posts()
    {
        var timelines = Service(1, ("ada", "star"));
        for (var i = 0; i < 50; i++)
        {
            Later(timelines, "star");
        }
        Assert.Equal([50, 49, 48], timelines.Timeline("ada", 3).Select(post => post.Id));
    }

    [Fact]
    public void Invalid_calls_are_refused()
    {
        Assert.ThrowsAny<ArgumentException>(() => new TimelineService(0, 10, clock));
        Assert.ThrowsAny<ArgumentException>(() => new TimelineService(10, 0, clock));
        var timelines = Service(10, ("ada", "linus"), ("ada", "linus"));
        Assert.ThrowsAny<ArgumentException>(() => timelines.Follow("ada", "ada"));
        Assert.ThrowsAny<ArgumentException>(() => timelines.Timeline("ada", -1));
        Assert.Equal(1, timelines.Followers("linus"));
        timelines.Unfollow("ada", "nobody");
        Assert.Equal(0, timelines.Followers("nobody"));
    }
}

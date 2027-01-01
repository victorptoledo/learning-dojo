namespace Dojo;

/// <summary>Home timelines with hybrid fan-out: push for normal authors, pull for celebrities.</summary>
public sealed class TimelineService
{
    public TimelineService(int celebrityThreshold, int inboxSize, TimeProvider clock)
    {
        throw new NotImplementedException("todo service");
    }

    /// <summary>Inbox insertions done by fan-out so far.</summary>
    public long InboxWrites => throw new NotImplementedException("todo inbox writes");

    public void Follow(string follower, string followee)
    {
        throw new NotImplementedException("todo follow");
    }

    public void Unfollow(string follower, string followee)
    {
        throw new NotImplementedException("todo unfollow");
    }

    /// <summary>The current number of followers.</summary>
    public int Followers(string user)
    {
        throw new NotImplementedException("todo followers");
    }

    /// <summary>Pushes to follower inboxes, or keeps the post for pulling when the author is a celebrity.</summary>
    public Post Post(string author)
    {
        throw new NotImplementedException("todo post");
    }

    /// <summary>The newest posts of the accounts the user currently follows.</summary>
    public IReadOnlyList<Post> Timeline(string user, int limit)
    {
        throw new NotImplementedException("todo timeline");
    }
}

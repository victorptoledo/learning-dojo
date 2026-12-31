namespace Dojo;

/// <summary>Home timelines with hybrid fan-out: push for normal authors, pull for celebrities.</summary>
public sealed class TimelineService
{
    private readonly int celebrityThreshold;
    private readonly int inboxSize;
    private readonly TimeProvider clock;
    private readonly Dictionary<string, HashSet<string>> followers = [];
    private readonly Dictionary<string, HashSet<string>> following = [];
    private readonly Dictionary<string, Queue<Post>> inboxes = [];
    private readonly Dictionary<string, List<Post>> pulled = [];
    private long lastId;

    public TimelineService(int celebrityThreshold, int inboxSize, TimeProvider clock)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(celebrityThreshold, 1);
        ArgumentOutOfRangeException.ThrowIfLessThan(inboxSize, 1);
        this.celebrityThreshold = celebrityThreshold;
        this.inboxSize = inboxSize;
        this.clock = clock;
    }

    /// <summary>Inbox insertions done by fan-out so far.</summary>
    public long InboxWrites { get; private set; }

    public void Follow(string follower, string followee)
    {
        if (follower == followee)
        {
            throw new ArgumentException("you cannot follow yourself");
        }
        GetOrAdd(followers, followee).Add(follower);
        GetOrAdd(following, follower).Add(followee);
    }

    public void Unfollow(string follower, string followee)
    {
        followers.GetValueOrDefault(followee)?.Remove(follower);
        following.GetValueOrDefault(follower)?.Remove(followee);
    }

    /// <summary>The current number of followers.</summary>
    public int Followers(string user)
    {
        return followers.GetValueOrDefault(user)?.Count ?? 0;
    }

    /// <summary>Pushes to follower inboxes, or keeps the post for pulling when the author is a celebrity.</summary>
    public Post Post(string author)
    {
        var post = new Post(++lastId, author, clock.GetUtcNow());
        var audience = followers.GetValueOrDefault(author) ?? [];
        if (audience.Count >= celebrityThreshold)
        {
            GetOrAdd(pulled, author).Add(post);
            return post;
        }
        foreach (var follower in audience)
        {
            var inbox = GetOrAdd(inboxes, follower);
            inbox.Enqueue(post);
            if (inbox.Count > inboxSize)
            {
                inbox.Dequeue();
            }
            InboxWrites++;
        }
        return post;
    }

    /// <summary>The newest posts of the accounts the user currently follows.</summary>
    public IReadOnlyList<Post> Timeline(string user, int limit)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(limit);
        var followees = following.GetValueOrDefault(user) ?? [];
        var pushed = (inboxes.GetValueOrDefault(user) ?? []).Where(post => followees.Contains(post.Author));
        var toPull = followees.SelectMany(followee => (pulled.GetValueOrDefault(followee) ?? []).TakeLast(limit));
        return [.. pushed.Concat(toPull)
            .OrderByDescending(post => post.At)
            .ThenByDescending(post => post.Id)
            .Take(limit)];
    }

    private static T GetOrAdd<T>(Dictionary<string, T> map, string key) where T : new()
    {
        if (!map.TryGetValue(key, out var value))
        {
            map[key] = value = new T();
        }
        return value;
    }
}

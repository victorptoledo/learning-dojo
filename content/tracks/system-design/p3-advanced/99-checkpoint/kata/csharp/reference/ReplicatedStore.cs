namespace Dojo;

/// <summary>A partitioned key-value store with asynchronous followers and session guarantees.</summary>
public sealed class ReplicatedStore
{
    private readonly Group[] groups;

    public ReplicatedStore(IReadOnlyList<IReadOnlyList<Node>> partitions)
    {
        if (partitions.Count == 0 || partitions.Any(nodes => nodes.Count == 0))
        {
            throw new ArgumentException("at least one partition, and one node in each");
        }
        var names = partitions.SelectMany(nodes => nodes).Select(node => node.Name).ToList();
        if (names.Distinct().Count() != names.Count)
        {
            throw new ArgumentException("a node serves one partition only");
        }
        groups = [.. partitions.Select(nodes => new Group(nodes))];
    }

    /// <summary>How many lost entries Replicate has dropped from the nodes.</summary>
    public int TruncatedEntries { get; private set; }

    public int PartitionFor(string key)
    {
        return (int)(Hashing.Hash64(key) % (ulong)groups.Length);
    }

    public string LeaderOf(int partition)
    {
        return GroupOf(partition).Leader.Name;
    }

    public int EpochOf(int partition)
    {
        return GroupOf(partition).Epoch;
    }

    /// <summary>Appends on the leader and returns the position.</summary>
    public int Put(Session session, string key, string value)
    {
        var partition = PartitionFor(key);
        var group = groups[partition];
        Seen(session, partition);
        if (group.Leader.IsDown)
        {
            throw new LeaderUnavailableException(partition);
        }
        var entry = group.Leader.Append(group.Epoch, key, value);
        session.Advance(partition, new Token(entry.Epoch, entry.Position));
        return entry.Position;
    }

    /// <summary>Reads from the first follower that keeps the session's guarantees, or from the leader.</summary>
    public string? Get(Session session, string key)
    {
        var partition = PartitionFor(key);
        var group = groups[partition];
        var seen = Seen(session, partition);
        var node = group.Followers().FirstOrDefault(node => group.Usable(node) && node.Position >= seen)
            ?? group.Leader;
        if (node.IsDown)
        {
            throw new LeaderUnavailableException(partition);
        }
        var value = node.Get(key);
        session.Advance(partition, new Token(group.Epoch, Math.Max(seen, node.Position)));
        return value;
    }

    /// <summary>Ships up to <paramref name="maxEntries"/> to each follower; returns how many in total.</summary>
    public int Replicate(int maxEntries)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(maxEntries, 1);
        var shipped = 0;
        foreach (var group in groups.Where(group => !group.Leader.IsDown))
        {
            foreach (var node in group.Followers())
            {
                if (!group.Usable(node))
                {
                    TruncatedEntries += node.TruncateTo(group.Survived(node.LastEpoch));
                }
                foreach (var entry in group.Leader.EntriesAfter(node.Position, maxEntries))
                {
                    node.Apply(entry);
                    shipped++;
                }
            }
        }
        return shipped;
    }

    /// <summary>How far a node is behind its leader.</summary>
    public int Lag(string node)
    {
        foreach (var group in groups)
        {
            if (group.Nodes.FirstOrDefault(candidate => candidate.Name == node) is { } found)
            {
                return Math.Max(0, group.Leader.Position - found.Position);
            }
        }
        throw new ArgumentException($"unknown node: {node}");
    }

    /// <summary>Promotes the most advanced follower of a partition whose leader is down.</summary>
    public Failover Failover(int partition)
    {
        var group = GroupOf(partition);
        var old = group.Leader;
        if (!old.IsDown)
        {
            throw new InvalidOperationException($"the leader of partition {partition} is up");
        }
        var next = group.Followers().Where(group.Usable).MaxBy(node => node.Position) // the first one on ties
            ?? throw new LeaderUnavailableException(partition);
        group.Promote(next);
        return new Failover(partition, old.Name, next.Name, group.Epoch, Math.Max(0, old.Position - next.Position));
    }

    private Group GroupOf(int partition) =>
        partition >= 0 && partition < groups.Length
            ? groups[partition]
            : throw new ArgumentOutOfRangeException(nameof(partition));

    /// <summary>The position the session has seen in this partition; throws if that write was lost.</summary>
    private int Seen(Session session, int partition)
    {
        if (session.Token(partition) is not { } token)
        {
            return 0;
        }
        return token.Position <= groups[partition].Survived(token.Epoch)
            ? token.Position
            : throw new LostWriteException(partition);
    }

    /// <summary>The nodes of one partition and the history of its epochs.</summary>
    private sealed class Group(IReadOnlyList<Node> nodes)
    {
        private readonly List<int> starts = [0]; // the position where epoch e began is at index e - 1

        public IReadOnlyList<Node> Nodes { get; } = [.. nodes];

        public Node Leader { get; private set; } = nodes[0];

        public int Epoch => starts.Count;

        /// <summary>The highest position of an epoch that is still part of the history.</summary>
        public int Survived(int epoch) => starts.Skip(epoch).DefaultIfEmpty(int.MaxValue).Min();

        public bool Usable(Node node) => node.Position <= Survived(node.LastEpoch);

        /// <summary>The followers that are up, in list order.</summary>
        public IEnumerable<Node> Followers() => Nodes.Where(node => node != Leader && !node.IsDown);

        public void Promote(Node node)
        {
            starts.Add(node.Position);
            Leader = node;
        }
    }
}

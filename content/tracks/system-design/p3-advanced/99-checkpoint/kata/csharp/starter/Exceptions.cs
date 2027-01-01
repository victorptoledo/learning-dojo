namespace Dojo;

/// <summary>Thrown by every call to a node that is down.</summary>
public class NodeDownException(string node) : Exception($"{node} is down");

/// <summary>The partition needs its leader (or a new one) and has none that can answer.</summary>
public class LeaderUnavailableException(int partition)
    : Exception($"partition {partition} has no leader that can answer");

/// <summary>The session saw a write that a failover lost, so its guarantees cannot be kept any more.</summary>
public class LostWriteException(int partition)
    : Exception($"this session saw a write of partition {partition} that a failover lost: start a new session");

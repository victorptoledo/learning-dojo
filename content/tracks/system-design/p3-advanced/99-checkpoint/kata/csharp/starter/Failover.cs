namespace Dojo;

/// <summary>What a failover did: who leads now, in which epoch, and how many acknowledged writes were lost.</summary>
public sealed record Failover(int Partition, string OldLeader, string NewLeader, int Epoch, int LostWrites);

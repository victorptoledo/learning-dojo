namespace Dojo;

/// <summary>Counters since the cache was created.</summary>
public readonly record struct CacheStats(long Hits, long Misses, long Evictions, long Expirations);

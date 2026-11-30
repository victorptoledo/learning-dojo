package dojo.cache;

/** Counters for a dashboard: lookups answered from the cache, lookups that went to the store, and entries held. */
public record Stats(long hits, long misses, int size) {}

import type { CacheStats } from "./cacheStats.ts";

/** A bounded cache with LRU eviction and a time to live per entry. */
export class LruTtlCache<K, V extends {}> {
  constructor(capacity: number, defaultTtlMs: number, now: () => number) {
    throw new Error("todo cache");
  }

  put(key: K, value: V, ttlMs?: number): void {
    throw new Error("todo put");
  }

  get(key: K): V | undefined {
    throw new Error("todo get");
  }

  /** The cached value, or the loader's result (loaded once, then cached). */
  async getOrLoad(key: K, loader: (key: K) => Promise<V>): Promise<V> {
    throw new Error("todo get or load");
  }

  /** Removes the key; true if a live entry was there. */
  invalidate(key: K): boolean {
    throw new Error("todo invalidate");
  }

  /** Live entries (expired ones are removed first). */
  size(): number {
    throw new Error("todo size");
  }

  stats(): CacheStats {
    throw new Error("todo stats");
  }
}

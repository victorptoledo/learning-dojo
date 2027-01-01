import type { CacheStats } from "./cacheStats.ts";

interface Entry<V> {
  readonly value: V;
  readonly expiresAt: number;
}

/** A bounded cache with LRU eviction and a time to live per entry. */
export class LruTtlCache<K, V extends {}> {
  private readonly capacity: number;
  private readonly defaultTtlMs: number;
  private readonly now: () => number;
  private readonly entries = new Map<K, Entry<V>>(); // least recently used first
  private readonly loading = new Map<K, Promise<V>>();
  private hits = 0;
  private misses = 0;
  private evictions = 0;
  private expirations = 0;

  constructor(capacity: number, defaultTtlMs: number, now: () => number) {
    if (capacity < 1) {
      throw new RangeError("capacity must be at least 1");
    }
    requirePositive(defaultTtlMs);
    this.capacity = capacity;
    this.defaultTtlMs = defaultTtlMs;
    this.now = now;
  }

  put(key: K, value: V, ttlMs: number = this.defaultTtlMs): void {
    requirePositive(ttlMs);
    const now = this.now();
    if (!this.entries.has(key) && this.entries.size >= this.capacity) {
      this.makeRoom(now);
    }
    this.entries.delete(key);
    this.entries.set(key, { value, expiresAt: now + ttlMs });
  }

  get(key: K): V | undefined {
    const value = this.lookup(key);
    if (value === undefined) {
      this.misses++;
    } else {
      this.hits++;
    }
    return value;
  }

  /** The cached value, or the loader's result (loaded once, then cached). */
  async getOrLoad(key: K, loader: (key: K) => Promise<V>): Promise<V> {
    const cached = this.lookup(key) ?? this.loading.get(key);
    if (cached !== undefined) {
      this.hits++;
      return cached;
    }
    this.misses++;
    const load = loader(key);
    this.loading.set(key, load); // before any await: later callers join this load
    try {
      const value = await load;
      this.put(key, value);
      return value;
    } finally {
      this.loading.delete(key);
    }
  }

  /** Removes the key; true if a live entry was there. */
  invalidate(key: K): boolean {
    const entry = this.entries.get(key);
    this.entries.delete(key);
    return entry !== undefined && this.now() < entry.expiresAt;
  }

  /** Live entries (expired ones are removed first). */
  size(): number {
    this.removeExpired(this.now());
    return this.entries.size;
  }

  stats(): CacheStats {
    const { hits, misses, evictions, expirations } = this;
    return { hits, misses, evictions, expirations };
  }

  private lookup(key: K): V | undefined {
    const entry = this.entries.get(key);
    if (entry === undefined) {
      return undefined;
    }
    this.entries.delete(key);
    if (this.now() >= entry.expiresAt) {
      this.expirations++;
      return undefined;
    }
    this.entries.set(key, entry); // now the most recently used
    return entry.value;
  }

  private makeRoom(now: number): void {
    this.removeExpired(now);
    if (this.entries.size >= this.capacity) {
      for (const eldest of this.entries.keys()) {
        this.entries.delete(eldest);
        this.evictions++;
        break;
      }
    }
  }

  private removeExpired(now: number): void {
    for (const [key, entry] of this.entries) {
      if (now >= entry.expiresAt) {
        this.entries.delete(key);
        this.expirations++;
      }
    }
  }
}

function requirePositive(ttlMs: number): void {
  if (!(ttlMs > 0)) {
    throw new RangeError("a TTL must be positive");
  }
}

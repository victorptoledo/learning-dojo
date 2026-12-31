import { BloomFilter } from "./bloomFilter.ts";
import { HashRing } from "./hashRing.ts";
import { ShardUnavailableError, UnavailableError, type Shard } from "./shard.ts";

interface ShardState {
  readonly shard: Shard;
  readonly filter: BloomFilter;
  failures: number;
  down: boolean;
}

/** Places keys on a ring of shards with replicas, health tracking and a Bloom filter per shard. */
export class ShardedClient {
  private readonly states = new Map<string, ShardState>();
  private readonly ring: HashRing;
  private readonly replicas: number;
  private readonly failureThreshold: number;
  private skipped = 0;

  constructor(shards: ReadonlyMap<string, Shard>, virtualNodes: number, replicas: number, failureThreshold: number) {
    if (shards.size === 0 || replicas < 1 || failureThreshold < 1) {
      throw new RangeError("need shards, at least one replica and a threshold of at least 1");
    }
    this.ring = new HashRing(virtualNodes);
    this.replicas = replicas;
    this.failureThreshold = failureThreshold;
    for (const [name, shard] of shards) {
      this.ring.add(name);
      this.states.set(name, { shard, filter: BloomFilter.forCapacity(100_000, 0.01), failures: 0, down: false });
    }
  }

  /** Writes to the healthy replicas; resolves to how many acknowledged. */
  async put(key: string, value: string): Promise<number> {
    let acks = 0;
    for (const state of this.healthyReplicas(key)) {
      try {
        await state.shard.put(key, value);
        state.failures = 0;
        state.filter.add(key);
        acks++;
      } catch (error) {
        this.failed(state, error);
      }
    }
    if (acks === 0) {
      throw new UnavailableError(`no replica of ${key} accepted the write`);
    }
    return acks;
  }

  /** The first value found on a healthy replica that may hold the key. */
  async get(key: string): Promise<string | undefined> {
    for (const state of this.healthyReplicas(key)) {
      if (!state.filter.mightContain(key)) {
        this.skipped++;
        continue;
      }
      try {
        const value = await state.shard.get(key);
        state.failures = 0;
        if (value !== undefined) {
          return value;
        }
      } catch (error) {
        this.failed(state, error);
      }
    }
    return undefined;
  }

  /** The names of the healthy shards, sorted. */
  healthy(): string[] {
    return [...this.states].filter(([, state]) => !state.down).map(([name]) => name).sort();
  }

  /** Pings the shards that are down and brings back those that answer. */
  async probe(): Promise<void> {
    for (const state of this.states.values()) {
      if (state.down && (await state.shard.ping())) {
        state.down = false;
        state.failures = 0;
      }
    }
  }

  /** Reads not sent to a shard because its Bloom filter ruled the key out. */
  skippedByFilter(): number {
    return this.skipped;
  }

  private healthyReplicas(key: string): ShardState[] {
    return this.ring
      .nodesFor(key, this.replicas)
      .map((name) => this.states.get(name)!)
      .filter((state) => !state.down);
  }

  /** Counts an unavailable shard; any other error is a bug and goes up. */
  private failed(state: ShardState, error: unknown): void {
    if (!(error instanceof ShardUnavailableError)) {
      throw error;
    }
    state.failures++;
    if (state.failures >= this.failureThreshold) {
      state.down = true;
    }
  }
}

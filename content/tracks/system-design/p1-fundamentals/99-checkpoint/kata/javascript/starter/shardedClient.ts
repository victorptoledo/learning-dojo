import { type Shard } from "./shard.ts";

/** Places keys on a ring of shards with replicas, health tracking and a Bloom filter per shard. */
export class ShardedClient {
  constructor(shards: ReadonlyMap<string, Shard>, virtualNodes: number, replicas: number, failureThreshold: number) {
    throw new Error("todo client");
  }

  /** Writes to the healthy replicas; resolves to how many acknowledged. */
  async put(key: string, value: string): Promise<number> {
    throw new Error("todo put");
  }

  /** The first value found on a healthy replica that may hold the key. */
  async get(key: string): Promise<string | undefined> {
    throw new Error("todo get");
  }

  /** The names of the healthy shards, sorted. */
  healthy(): string[] {
    throw new Error("todo healthy");
  }

  /** Pings the shards that are down and brings back those that answer. */
  async probe(): Promise<void> {
    throw new Error("todo probe");
  }

  /** Reads not sent to a shard because its Bloom filter ruled the key out. */
  skippedByFilter(): number {
    throw new Error("todo skipped");
  }
}

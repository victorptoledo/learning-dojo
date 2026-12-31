import type { Failover } from "./failover.ts";
import type { Node } from "./node.ts";
import type { Session } from "./session.ts";

/** A partitioned key-value store with asynchronous followers and session guarantees. */
export class ReplicatedStore {
  constructor(partitions: readonly (readonly Node[])[]) {
    throw new Error("todo store");
  }

  partitionFor(key: string): number {
    throw new Error("todo partition for a key");
  }

  leaderOf(partition: number): string {
    throw new Error("todo leader of a partition");
  }

  epochOf(partition: number): number {
    throw new Error("todo epoch of a partition");
  }

  /** Appends on the leader and returns the position. */
  put(session: Session, key: string, value: string): number {
    throw new Error("todo put");
  }

  /** Reads from the first follower that keeps the session's guarantees, or from the leader. */
  get(session: Session, key: string): string | undefined {
    throw new Error("todo get");
  }

  /** Ships up to `maxEntries` to each follower; returns how many in total. */
  replicate(maxEntries: number): number {
    throw new Error("todo replicate");
  }

  /** How far a node is behind its leader. */
  lag(node: string): number {
    throw new Error("todo lag");
  }

  /** Promotes the most advanced follower of a partition whose leader is down. */
  failover(partition: number): Failover {
    throw new Error("todo failover");
  }

  /** How many lost entries `replicate` has dropped from the nodes. */
  truncatedEntries(): number {
    throw new Error("todo truncated entries");
  }
}

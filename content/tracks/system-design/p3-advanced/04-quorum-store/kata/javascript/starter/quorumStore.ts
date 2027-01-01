import { type Replica } from "./replica.ts";

/** The coordinator of a leaderless store with N replicas, write quorum W and read quorum R. */
export class QuorumStore {
  constructor(replicas: readonly Replica[], w: number, r: number) {
    throw new Error("todo store");
  }

  /** True when every read quorum overlaps every write quorum (W + R > N). */
  overlapping(): boolean {
    throw new Error("todo overlapping");
  }

  /** Writes to every reachable replica; rejects with fewer than W acknowledgements. */
  async put(key: string, value: string): Promise<number> {
    throw new Error("todo put");
  }

  /** Reads R replicas, resolves to the newest value and repairs the stale ones. */
  async get(key: string): Promise<string | undefined> {
    throw new Error("todo get");
  }

  /** Repair writes sent by reads so far. */
  readRepairs(): number {
    throw new Error("todo read repairs");
  }
}

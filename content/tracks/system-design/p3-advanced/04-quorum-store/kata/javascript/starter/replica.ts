/** A value with the version the coordinator gave it; higher versions are newer. */
export interface Versioned {
  readonly value: string;
  readonly version: number;
}

/** A replica that cannot be reached. */
export class ReplicaDownError extends Error {
  override readonly name = "ReplicaDownError";
}

/** Fewer replicas than the quorum answered. */
export class QuorumNotReachedError extends Error {
  override readonly name = "QuorumNotReachedError";
}

/** One in-memory replica. It keeps the highest version it was sent for each key. */
export class Replica {
  up = true;
  reads = 0;
  writes = 0;
  private readonly name: string;
  private readonly data = new Map<string, Versioned>();

  constructor(name: string) {
    this.name = name;
  }

  async write(key: string, versioned: Versioned): Promise<void> {
    this.check();
    this.writes++;
    if (versioned.version > (this.data.get(key)?.version ?? 0)) {
      this.data.set(key, versioned);
    }
  }

  async read(key: string): Promise<Versioned | undefined> {
    this.check();
    this.reads++;
    return this.data.get(key);
  }

  /** What the replica holds, even while down (for tests and debugging). */
  stored(key: string): Versioned | undefined {
    return this.data.get(key);
  }

  private check(): void {
    if (!this.up) {
      throw new ReplicaDownError(`${this.name} is down`);
    }
  }
}

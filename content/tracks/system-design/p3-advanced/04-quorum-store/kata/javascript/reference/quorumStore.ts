import { QuorumNotReachedError, ReplicaDownError, type Replica, type Versioned } from "./replica.ts";

/** The coordinator of a leaderless store with N replicas, write quorum W and read quorum R. */
export class QuorumStore {
  private readonly replicas: readonly Replica[];
  private readonly w: number;
  private readonly r: number;
  private lastVersion = 0;
  private repairs = 0;

  constructor(replicas: readonly Replica[], w: number, r: number) {
    const n = replicas.length;
    if (w < 1 || w > n || r < 1 || r > n) {
      throw new RangeError("need N >= 1 and 1 <= W, R <= N");
    }
    this.replicas = [...replicas];
    this.w = w;
    this.r = r;
  }

  /** True when every read quorum overlaps every write quorum (W + R > N). */
  overlapping(): boolean {
    return this.w + this.r > this.replicas.length;
  }

  /** Writes to every reachable replica; rejects with fewer than W acknowledgements. */
  async put(key: string, value: string): Promise<number> {
    const versioned = { value, version: ++this.lastVersion };
    const written = await Promise.all(this.replicas.map((replica) => write(replica, key, versioned)));
    const acks = written.filter((ack) => ack).length;
    if (acks < this.w) {
      throw new QuorumNotReachedError(`write of ${key}: ${acks} of ${this.w} acknowledgements`);
    }
    return versioned.version;
  }

  /** Reads R replicas, resolves to the newest value and repairs the stale ones. */
  async get(key: string): Promise<string | undefined> {
    const answers: { replica: Replica; versioned: Versioned | undefined }[] = [];
    for (const replica of this.replicas) {
      if (answers.length === this.r) {
        break;
      }
      try {
        answers.push({ replica, versioned: await replica.read(key) });
      } catch (error) {
        ignoreDown(error); // try the next replica
      }
    }
    if (answers.length < this.r) {
      throw new QuorumNotReachedError(`read of ${key}: ${answers.length} of ${this.r} answers`);
    }
    const newest = answers
      .map(({ versioned }) => versioned)
      .reduce((best, versioned) => ((versioned?.version ?? 0) > (best?.version ?? 0) ? versioned : best));
    if (newest === undefined) {
      return undefined;
    }
    for (const { replica, versioned } of answers) {
      if ((versioned?.version ?? 0) < newest.version && (await write(replica, key, newest))) {
        this.repairs++;
      }
    }
    return newest.value;
  }

  /** Repair writes sent by reads so far. */
  readRepairs(): number {
    return this.repairs;
  }
}

/** Resolves to false when the replica is down: it simply does not acknowledge. */
async function write(replica: Replica, key: string, versioned: Versioned): Promise<boolean> {
  try {
    await replica.write(key, versioned);
    return true;
  } catch (error) {
    ignoreDown(error);
    return false;
  }
}

function ignoreDown(error: unknown): void {
  if (!(error instanceof ReplicaDownError)) {
    throw error;
  }
}

import { NodeDownError } from "./errors.ts";

/** One write in a partition's replication log: positions are 1, 2, 3, ... */
export interface LogEntry {
  readonly epoch: number;
  readonly position: number;
  readonly key: string;
  readonly value: string;
}

/**
 * A copy of one partition: its replication log and the data the log produces. The leader appends;
 * followers apply the leader's entries in order.
 */
export class Node {
  readonly name: string;
  isDown = false;
  reads = 0;
  private readonly log: LogEntry[] = [];
  private data = new Map<string, string>();

  constructor(name: string) {
    this.name = name;
  }

  /** Position of the last entry in this node's log (0 when empty). */
  get position(): number {
    return this.log.length;
  }

  /** Epoch of the last entry in this node's log (0 when empty). */
  get lastEpoch(): number {
    return this.log.at(-1)?.epoch ?? 0;
  }

  /** As a leader: writes the next entry of the log, in the given epoch. */
  append(epoch: number, key: string, value: string): LogEntry {
    const entry = { epoch, position: this.position + 1, key, value };
    this.apply(entry);
    return entry;
  }

  /** As a follower: applies the leader's entry that comes right after this node's position. */
  apply(entry: LogEntry): void {
    this.checkUp();
    if (entry.position !== this.position + 1) {
      throw new Error(`${this.name} is at ${this.position} and cannot apply entry ${entry.position}`);
    }
    this.log.push(entry);
    this.data.set(entry.key, entry.value);
  }

  /** Up to `limit` entries after a position, in order. */
  entriesAfter(position: number, limit: number): LogEntry[] {
    this.checkUp();
    return this.log.slice(position, position + limit);
  }

  get(key: string): string | undefined {
    this.checkUp();
    this.reads++;
    return this.data.get(key);
  }

  /** Drops every entry after `position` and rebuilds the data; returns how many went. */
  truncateTo(position: number): number {
    this.checkUp();
    const dropped = this.log.splice(position).length;
    this.data = new Map(this.log.map(({ key, value }) => [key, value]));
    return dropped;
  }

  crash(): void {
    this.isDown = true;
  }

  restart(): void {
    this.isDown = false;
  }

  private checkUp(): void {
    if (this.isDown) {
      throw new NodeDownError(`${this.name} is down`);
    }
  }
}

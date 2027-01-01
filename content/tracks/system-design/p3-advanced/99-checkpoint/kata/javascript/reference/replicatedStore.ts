import { LeaderUnavailableError, LostWriteError } from "./errors.ts";
import type { Failover } from "./failover.ts";
import { hash64 } from "./hashing.ts";
import type { Node } from "./node.ts";
import type { Session } from "./session.ts";

/** The nodes of one partition and the history of its epochs. */
class Group {
  readonly nodes: readonly Node[];
  leader: Node;
  /** The position where epoch e began is at index e - 1. */
  readonly starts = [0];

  constructor(nodes: readonly Node[]) {
    this.nodes = [...nodes];
    this.leader = nodes[0]!;
  }

  get epoch(): number {
    return this.starts.length;
  }

  /** The highest position of an epoch that is still part of the history. */
  survived(epoch: number): number {
    return Math.min(...this.starts.slice(epoch));
  }

  usable(node: Node): boolean {
    return node.position <= this.survived(node.lastEpoch);
  }

  /** The followers that are up, in list order. */
  followers(): Node[] {
    return this.nodes.filter((node) => node !== this.leader && !node.isDown);
  }
}

/** A partitioned key-value store with asynchronous followers and session guarantees. */
export class ReplicatedStore {
  private readonly groups: readonly Group[];
  private truncated = 0;

  constructor(partitions: readonly (readonly Node[])[]) {
    if (partitions.length === 0 || partitions.some((nodes) => nodes.length === 0)) {
      throw new RangeError("at least one partition, and one node in each");
    }
    const names = partitions.flat().map((node) => node.name);
    if (new Set(names).size !== names.length) {
      throw new RangeError("a node serves one partition only");
    }
    this.groups = partitions.map((nodes) => new Group(nodes));
  }

  partitionFor(key: string): number {
    return Number(hash64(key) % BigInt(this.groups.length));
  }

  leaderOf(partition: number): string {
    return this.group(partition).leader.name;
  }

  epochOf(partition: number): number {
    return this.group(partition).epoch;
  }

  /** Appends on the leader and returns the position. */
  put(session: Session, key: string, value: string): number {
    const partition = this.partitionFor(key);
    const { leader, epoch } = this.group(partition);
    this.seen(session, partition);
    if (leader.isDown) {
      throw new LeaderUnavailableError(`the leader of partition ${partition} is down`);
    }
    const { position } = leader.append(epoch, key, value);
    session.advance(partition, { epoch, position });
    return position;
  }

  /** Reads from the first follower that keeps the session's guarantees, or from the leader. */
  get(session: Session, key: string): string | undefined {
    const partition = this.partitionFor(key);
    const group = this.group(partition);
    const seen = this.seen(session, partition);
    const ready = group.followers().find((node) => group.usable(node) && node.position >= seen);
    const node = ready ?? group.leader;
    if (node.isDown) {
      throw new LeaderUnavailableError(`no node of partition ${partition} can answer`);
    }
    const value = node.get(key);
    session.advance(partition, { epoch: group.epoch, position: Math.max(seen, node.position) });
    return value;
  }

  /** Ships up to `maxEntries` to each follower; returns how many in total. */
  replicate(maxEntries: number): number {
    if (maxEntries < 1) {
      throw new RangeError("maxEntries must be at least 1");
    }
    let shipped = 0;
    for (const group of this.groups.filter(({ leader }) => !leader.isDown)) {
      for (const node of group.followers()) {
        if (!group.usable(node)) {
          this.truncated += node.truncateTo(group.survived(node.lastEpoch));
        }
        for (const entry of group.leader.entriesAfter(node.position, maxEntries)) {
          node.apply(entry);
          shipped++;
        }
      }
    }
    return shipped;
  }

  /** How far a node is behind its leader. */
  lag(node: string): number {
    for (const { leader, nodes } of this.groups) {
      const found = nodes.find(({ name }) => name === node);
      if (found !== undefined) {
        return Math.max(0, leader.position - found.position);
      }
    }
    throw new RangeError(`unknown node: ${node}`);
  }

  /** Promotes the most advanced follower of a partition whose leader is down. */
  failover(partition: number): Failover {
    const group = this.group(partition);
    const old = group.leader;
    if (!old.isDown) {
      throw new Error(`the leader of partition ${partition} is up`);
    }
    const [first, ...rest] = group.followers().filter((node) => group.usable(node));
    if (first === undefined) {
      throw new LeaderUnavailableError(`partition ${partition} has no follower to promote`);
    }
    const next = rest.reduce((best, node) => (node.position > best.position ? node : best), first);
    group.starts.push(next.position);
    group.leader = next;
    return {
      partition,
      oldLeader: old.name,
      newLeader: next.name,
      epoch: group.epoch,
      lostWrites: Math.max(0, old.position - next.position),
    };
  }

  /** How many lost entries `replicate` has dropped from the nodes. */
  truncatedEntries(): number {
    return this.truncated;
  }

  private group(partition: number): Group {
    const group = this.groups[partition];
    if (group === undefined) {
      throw new RangeError(`no partition ${partition}`);
    }
    return group;
  }

  /** The position the session has seen in this partition; throws if that write was lost. */
  private seen(session: Session, partition: number): number {
    const token = session.token(partition);
    if (token === undefined) {
      return 0;
    }
    if (token.position > this.group(partition).survived(token.epoch)) {
      throw new LostWriteError(`a failover of partition ${partition} lost a write this session saw`);
    }
    return token.position;
  }
}

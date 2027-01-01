import { hash64 } from "./hashing.ts";
import type { Move } from "./move.ts";

/** Fixed partitions assigned to nodes, rebalanced with as few moves as possible. */
export class PartitionMap {
  private readonly partitions: number;
  private readonly owner: string[] = [];
  private readonly owned = new Map<string, number[]>(); // ascending partitions of each node

  constructor(partitions: number) {
    if (partitions < 1) {
      throw new RangeError("at least one partition");
    }
    this.partitions = partitions;
  }

  /** The partition of a key: it never changes. */
  partitionFor(key: string): number {
    return Number(hash64(key) % BigInt(this.partitions));
  }

  /** Adds a node and returns the partitions moved to it. */
  addNode(node: string): Move[] {
    if (this.owned.has(node)) {
      throw new RangeError(`${node} is already in the cluster`);
    }
    if (this.owned.size === 0) {
      this.owned.set(node, Array.from({ length: this.partitions }, (_, p) => p));
      this.owner.push(...Array<string>(this.partitions).fill(node));
      return [];
    }
    const moves: Move[] = [];
    const share = Math.floor(this.partitions / (this.owned.size + 1));
    for (let i = 0; i < share; i++) {
      const donor = this.best((load, bestLoad) => load > bestLoad);
      moves.push({ partition: this.owned.get(donor)!.pop()!, from: donor, to: node });
    }
    this.owned.set(node, []);
    moves.forEach((move) => this.give(move));
    return moves;
  }

  /** Removes a node and returns where its partitions went. */
  removeNode(node: string): Move[] {
    const leaving = this.owned.get(node);
    if (leaving === undefined) {
      throw new RangeError(`${node} is not in the cluster`);
    }
    if (this.owned.size === 1) {
      throw new Error("cannot remove the last node");
    }
    this.owned.delete(node);
    return leaving.map((partition) => {
      const move = { partition, from: node, to: this.best((load, bestLoad) => load < bestLoad) };
      this.give(move);
      return move;
    });
  }

  ownerOf(partition: number): string {
    if (partition < 0 || partition >= this.partitions) {
      throw new RangeError(`no partition ${partition}`);
    }
    if (this.owned.size === 0) {
      throw new Error("the cluster has no nodes");
    }
    return this.owner[partition]!;
  }

  nodeFor(key: string): string {
    return this.ownerOf(this.partitionFor(key));
  }

  /** Every node, sorted, with its partitions in ascending order. */
  assignment(): Map<string, number[]> {
    return new Map(this.names().map((node) => [node, [...this.owned.get(node)!]]));
  }

  private names(): string[] {
    return [...this.owned.keys()].sort();
  }

  /** The first node, by name, whose load beats every other one. */
  private best(beats: (load: number, bestLoad: number) => boolean): string {
    const load = (node: string) => this.owned.get(node)!.length;
    return this.names().reduce((best, node) => (beats(load(node), load(best)) ? node : best));
  }

  private give({ partition, to }: Move): void {
    const mine = this.owned.get(to)!;
    mine.push(partition);
    mine.sort((a, b) => a - b);
    this.owner[partition] = to;
  }
}

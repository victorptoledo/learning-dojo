import { hash64 } from "./hashing.ts";

interface Point {
  readonly hash: bigint;
  readonly node: string;
}

/** A consistent hash ring with virtual nodes. */
export class HashRing {
  private readonly virtualNodes: number;
  private readonly names = new Set<string>();
  private points: Point[] = []; // always sorted by hash

  constructor(virtualNodes: number) {
    if (virtualNodes < 1) {
      throw new RangeError("at least one virtual node per node");
    }
    this.virtualNodes = virtualNodes;
  }

  /** Places the node at its virtual points. Adding it twice changes nothing. */
  add(node: string): void {
    if (node.trim() === "") {
      throw new RangeError("a node needs a name");
    }
    if (this.names.has(node)) {
      return;
    }
    this.names.add(node);
    for (let i = 0; i < this.virtualNodes; i++) {
      this.points.push({ hash: hash64(`${node}#${i}`), node });
    }
    this.points.sort((a, b) => (a.hash < b.hash ? -1 : a.hash > b.hash ? 1 : 0));
  }

  /** Removes the node's points; an unknown node is ignored. */
  remove(node: string): void {
    if (this.names.delete(node)) {
      this.points = this.points.filter((point) => point.node !== node);
    }
  }

  /** The node names, sorted. */
  nodes(): string[] {
    return [...this.names].sort();
  }

  /** The first node at or after the key's point, wrapping around. */
  nodeFor(key: string): string {
    const owner = this.points[this.start(key)];
    if (owner === undefined) {
      throw new Error("the ring has no nodes");
    }
    return owner.node;
  }

  /** The owner and the next distinct nodes clockwise: the replicas of the key. */
  nodesFor(key: string, count: number): string[] {
    if (count < 0) {
      throw new RangeError("count cannot be negative");
    }
    const wanted = Math.min(count, this.names.size);
    const found = new Set<string>();
    const start = this.start(key);
    for (let step = 0; found.size < wanted; step++) {
      found.add(this.points[(start + step) % this.points.length]!.node);
    }
    return [...found];
  }

  /** The index of the first point at or after the key's, or 0 past the end. */
  private start(key: string): number {
    const hash = hash64(key);
    let low = 0;
    let high = this.points.length;
    while (low < high) {
      const middle = (low + high) >>> 1;
      if (this.points[middle]!.hash < hash) {
        low = middle + 1;
      } else {
        high = middle;
      }
    }
    return low < this.points.length ? low : 0;
  }
}

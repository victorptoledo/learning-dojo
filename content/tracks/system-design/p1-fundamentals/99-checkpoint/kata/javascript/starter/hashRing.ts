import { hash64 } from "./hashing.ts";

/** A consistent hash ring with virtual nodes (the Hash Ring kata, solved). */
export class HashRing {
  private readonly virtualNodes: number;
  private readonly names = new Set<string>();
  private readonly points: { hash: bigint; node: string }[] = [];

  constructor(virtualNodes: number) {
    if (virtualNodes < 1) {
      throw new RangeError("at least one virtual node per node");
    }
    this.virtualNodes = virtualNodes;
  }

  add(node: string): void {
    if (this.names.has(node)) return;
    this.names.add(node);
    for (let i = 0; i < this.virtualNodes; i++) {
      this.points.push({ hash: hash64(`${node}#${i}`), node });
    }
    this.points.sort((a, b) => (a.hash < b.hash ? -1 : a.hash > b.hash ? 1 : 0));
  }

  /** The owner and the next distinct nodes clockwise. */
  nodesFor(key: string, count: number): string[] {
    const wanted = Math.min(count, this.names.size);
    const hash = hash64(key);
    const start = Math.max(0, this.points.findIndex((point) => point.hash >= hash));
    const found = new Set<string>();
    for (let step = 0; found.size < wanted; step++) {
      found.add(this.points[(start + step) % this.points.length]!.node);
    }
    return [...found];
  }
}

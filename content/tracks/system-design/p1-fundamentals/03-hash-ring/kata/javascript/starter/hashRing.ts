/** A consistent hash ring with virtual nodes. */
export class HashRing {
  constructor(virtualNodes: number) {
    throw new Error("todo ring");
  }

  /** Places the node at its virtual points. Adding it twice changes nothing. */
  add(node: string): void {
    throw new Error("todo add");
  }

  /** Removes the node's points; an unknown node is ignored. */
  remove(node: string): void {
    throw new Error("todo remove");
  }

  /** The node names, sorted. */
  nodes(): string[] {
    throw new Error("todo nodes");
  }

  /** The first node at or after the key's point, wrapping around. */
  nodeFor(key: string): string {
    throw new Error("todo node for a key");
  }

  /** The owner and the next distinct nodes clockwise: the replicas of the key. */
  nodesFor(key: string, count: number): string[] {
    throw new Error("todo replicas of a key");
  }
}

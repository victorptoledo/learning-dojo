import type { Move } from "./move.ts";

/** Fixed partitions assigned to nodes, rebalanced with as few moves as possible. */
export class PartitionMap {
  constructor(partitions: number) {
    throw new Error("todo partition map");
  }

  /** The partition of a key: it never changes. */
  partitionFor(key: string): number {
    throw new Error("todo partition for a key");
  }

  /** Adds a node and returns the partitions moved to it. */
  addNode(node: string): Move[] {
    throw new Error("todo add node");
  }

  /** Removes a node and returns where its partitions went. */
  removeNode(node: string): Move[] {
    throw new Error("todo remove node");
  }

  ownerOf(partition: number): string {
    throw new Error("todo owner of a partition");
  }

  nodeFor(key: string): string {
    throw new Error("todo node for a key");
  }

  /** Every node, sorted, with its partitions in ascending order. */
  assignment(): Map<string, number[]> {
    throw new Error("todo assignment");
  }
}

/** Disjoint sets with path compression and union by size. */
export class UnionFind {
  constructor(n: number) {
    throw new Error("todo union find");
  }

  /** The number of sets. */
  get components(): number {
    throw new Error("todo components");
  }

  /** The representative of the set of x. */
  find(x: number): number {
    throw new Error("todo find");
  }

  /** Merges two sets; false when they were one already. */
  union(a: number, b: number): boolean {
    throw new Error("todo union");
  }

  connected(a: number, b: number): boolean {
    throw new Error("todo connected");
  }

  /** The number of elements in the set of x. */
  size(x: number): number {
    throw new Error("todo size");
  }
}

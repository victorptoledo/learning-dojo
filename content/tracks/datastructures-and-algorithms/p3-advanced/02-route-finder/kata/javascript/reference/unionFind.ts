/** Disjoint sets with path compression and union by size. */
export class UnionFind {
  private readonly parent: Int32Array;
  private readonly sizes: Int32Array;
  private sets: number;

  constructor(n: number) {
    this.parent = Int32Array.from({ length: n }, (_, i) => i);
    this.sizes = new Int32Array(n).fill(1);
    this.sets = n;
  }

  /** The number of sets. */
  get components(): number {
    return this.sets;
  }

  /** The representative of the set of x. */
  find(x: number): number {
    const { parent } = this;
    if (!(x in parent)) {
      throw new RangeError(`no element ${x}`);
    }
    let root = x;
    while (parent[root] !== root) {
      root = parent[root]!;
    }
    while (parent[x] !== root) { // second pass: point the whole path at the root
      const next = parent[x]!;
      parent[x] = root;
      x = next;
    }
    return root;
  }

  /** Merges two sets; false when they were one already. */
  union(a: number, b: number): boolean {
    let large = this.find(a);
    let small = this.find(b);
    if (large === small) {
      return false;
    }
    if (this.sizes[large]! < this.sizes[small]!) {
      [large, small] = [small, large];
    }
    this.parent[small] = large;
    this.sizes[large]! += this.sizes[small]!;
    this.sets--;
    return true;
  }

  connected(a: number, b: number): boolean {
    return this.find(a) === this.find(b);
  }

  /** The number of elements in the set of x. */
  size(x: number): number {
    return this.sizes[this.find(x)]!;
  }
}

export type Update = readonly [lo: number, hi: number, delta: number];

/** n zeros after adding the delta of each update to the positions of [lo, hi). */
export function applyRangeAdds(n: number, updates: Iterable<Update>): number[] {
  throw new Error("todo apply range adds");
}

/** Changes of one value and sums of a range in O(log n), and a search by prefix. */
export class Fenwick {
  constructor(values: readonly number[]) {
    throw new Error("todo fenwick");
  }

  get size(): number {
    throw new Error("todo size");
  }

  get(index: number): number {
    throw new Error("todo get");
  }

  set(index: number, value: number): void {
    throw new Error("todo set");
  }

  add(index: number, delta: number): void {
    throw new Error("todo add");
  }

  /** The sum of the values in [lo, hi). */
  sum(lo: number, hi: number): number {
    throw new Error("todo sum");
  }

  /** The smallest p such that the values of [0, p] add up to the target, or -1. */
  firstReaching(target: number): number {
    throw new Error("todo first reaching");
  }
}

/** The minimum of a range of fixed values in O(1). */
export class SparseMin {
  constructor(values: readonly number[]) {
    throw new Error("todo sparse min");
  }

  /** The minimum of [lo, hi), which cannot be empty. */
  min(lo: number, hi: number): number {
    throw new Error("todo min");
  }
}

/** Changes of one value, and the maximum of a range and its first position, in O(log n). */
export class MaxTree {
  constructor(values: readonly number[]) {
    throw new Error("todo max tree");
  }

  set(index: number, value: number): void {
    throw new Error("todo set");
  }

  /** The maximum of [lo, hi), which cannot be empty. */
  max(lo: number, hi: number): number {
    throw new Error("todo max");
  }

  /** The first position of the maximum of [lo, hi). */
  argMax(lo: number, hi: number): number {
    throw new Error("todo arg max");
  }
}

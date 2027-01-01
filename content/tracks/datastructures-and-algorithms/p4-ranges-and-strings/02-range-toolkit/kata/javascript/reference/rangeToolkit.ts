export type Update = readonly [lo: number, hi: number, delta: number];

/** n zeros after adding the delta of each update to the positions of [lo, hi). */
export function applyRangeAdds(n: number, updates: Iterable<Update>): number[] {
  if (n < 0) {
    throw new RangeError(`negative size ${n}`);
  }
  const differences = new Array<number>(n + 1).fill(0);
  for (const [lo, hi, delta] of updates) {
    checkRange(lo, hi, n);
    differences[lo]! += delta;
    differences[hi]! -= delta;
  }
  let running = 0;
  return differences.slice(0, n).map((difference) => (running += difference));
}

/** Changes of one value and sums of a range in O(log n), and a search by prefix. */
export class Fenwick {
  private readonly values: number[];
  private readonly tree: number[]; // 1-based
  private negatives: number;

  constructor(values: readonly number[]) {
    this.values = [...values];
    this.negatives = values.filter((value) => value < 0).length;
    this.tree = [0, ...values];
    for (let i = 1; i <= values.length; i++) {
      const parent = i + (i & -i);
      if (parent <= values.length) {
        this.tree[parent]! += this.tree[i]!;
      }
    }
  }

  get size(): number {
    return this.values.length;
  }

  get(index: number): number {
    checkIndex(index, this.size);
    return this.values[index]!;
  }

  set(index: number, value: number): void {
    const old = this.get(index);
    this.negatives += Number(value < 0) - Number(old < 0);
    this.values[index] = value;
    for (let i = index + 1; i <= this.size; i += i & -i) {
      this.tree[i]! += value - old;
    }
  }

  add(index: number, delta: number): void {
    this.set(index, this.get(index) + delta);
  }

  /** The sum of the values in [lo, hi). */
  sum(lo: number, hi: number): number {
    checkRange(lo, hi, this.size);
    return this.prefix(hi) - this.prefix(lo);
  }

  /** The smallest p such that the values of [0, p] add up to the target, or -1. */
  firstReaching(target: number): number {
    if (target < 1) {
      throw new RangeError(`the target must be positive: ${target}`);
    }
    if (this.negatives > 0) {
      throw new Error("a negative value breaks the search by prefix");
    }
    let position = 0; // how many values are known to add up to less than the target
    for (let step = 2 ** 30; step > 0; step >>= 1) {
      const next = position + step;
      if (next <= this.size && this.tree[next]! < target) {
        position = next;
        target -= this.tree[next]!;
      }
    }
    return position < this.size ? position : -1;
  }

  private prefix(count: number): number {
    let total = 0;
    for (let i = count; i > 0; i -= i & -i) {
      total += this.tree[i]!;
    }
    return total;
  }
}

/** The minimum of a range of fixed values in O(1). */
export class SparseMin {
  /** table[k][i]: the minimum of the 2^k values from i. */
  private readonly table: Float64Array[];

  constructor(values: readonly number[]) {
    let level = Float64Array.from(values);
    this.table = [level];
    for (let width = 1; 2 * width <= values.length; width *= 2) {
      const previous = level;
      level = new Float64Array(previous.length - width);
      for (let i = 0; i < level.length; i++) {
        level[i] = Math.min(previous[i]!, previous[i + width]!);
      }
      this.table.push(level);
    }
  }

  /** The minimum of [lo, hi), which cannot be empty. */
  min(lo: number, hi: number): number {
    checkRange(lo, hi, this.table[0]!.length);
    checkNotEmpty(lo, hi);
    const k = 31 - Math.clz32(hi - lo);
    const level = this.table[k]!;
    return Math.min(level[lo]!, level[hi - (1 << k)]!);
  }
}

/** Changes of one value, and the maximum of a range and its first position, in O(log n). */
export class MaxTree {
  private readonly values: number[];
  private readonly best: Int32Array; // the position of the maximum of each node

  constructor(values: readonly number[]) {
    const n = values.length;
    this.values = [...values];
    this.best = Int32Array.from({ length: 2 * n }, (_, node) => Math.max(0, node - n));
    for (let node = n - 1; node > 0; node--) {
      this.update(node);
    }
  }

  set(index: number, value: number): void {
    checkIndex(index, this.values.length);
    this.values[index] = value;
    for (let node = (index + this.values.length) >> 1; node > 0; node >>= 1) {
      this.update(node);
    }
  }

  /** The maximum of [lo, hi), which cannot be empty. */
  max(lo: number, hi: number): number {
    return this.values[this.argMax(lo, hi)]!;
  }

  /** The first position of the maximum of [lo, hi). */
  argMax(lo: number, hi: number): number {
    const n = this.values.length;
    checkRange(lo, hi, n);
    checkNotEmpty(lo, hi);
    let best = lo;
    for (let low = lo + n, high = hi + n; low < high; low >>= 1, high >>= 1) {
      if (low % 2 === 1) {
        best = this.better(best, this.best[low++]!);
      }
      if (high % 2 === 1) {
        best = this.better(best, this.best[--high]!);
      }
    }
    return best;
  }

  private update(node: number): void {
    this.best[node] = this.better(this.best[2 * node]!, this.best[2 * node + 1]!);
  }

  private better(a: number, b: number): number {
    const difference = this.values[a]! - this.values[b]!;
    return difference > 0 || (difference === 0 && a < b) ? a : b;
  }
}

function checkIndex(index: number, n: number): void {
  if (!(index >= 0 && index < n)) {
    throw new RangeError(`no position ${index} in ${n} values`);
  }
}

function checkRange(lo: number, hi: number, n: number): void {
  if (!(lo >= 0 && lo <= hi && hi <= n)) {
    throw new RangeError(`bad range [${lo}, ${hi}) of ${n} values`);
  }
}

function checkNotEmpty(lo: number, hi: number): void {
  if (lo === hi) {
    throw new RangeError(`the range [${lo}, ${hi}) is empty`);
  }
}

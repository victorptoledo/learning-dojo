/** A number per line, with a Fenwick tree of sums and a segment tree of the largest. */
class Counts {
  /** A power of two. */
  private readonly capacity: number;
  private readonly values: Float64Array;
  private readonly sums: Float64Array;
  /** Positions, with the leaves at capacity + i. */
  private readonly best: Uint32Array;

  constructor(values: ArrayLike<number>, capacity: number) {
    this.capacity = capacity;
    this.values = new Float64Array(capacity);
    this.values.set(values);
    this.sums = new Float64Array(capacity + 1);
    this.sums.set(this.values, 1);
    for (let i = 1; i <= capacity; i++) {
      const parent = i + (i & -i);
      if (parent <= capacity) {
        this.sums[parent]! += this.sums[i]!;
      }
    }
    this.best = Uint32Array.from({ length: 2 * capacity }, (_, i) => Math.max(0, i - capacity));
    for (let i = capacity - 1; i > 0; i--) {
      this.best[i] = this.better(this.best[2 * i]!, this.best[2 * i + 1]!);
    }
  }

  grown(): Counts {
    return new Counts(this.values, 2 * this.capacity);
  }

  set(line: number, value: number): void {
    const delta = value - this.values[line]!;
    if (delta === 0) {
      return;
    }
    this.values[line] = value;
    for (let i = line + 1; i <= this.capacity; i += i & -i) {
      this.sums[i]! += delta;
    }
    for (let i = (line + this.capacity) >> 1; i > 0; i >>= 1) {
      this.best[i] = this.better(this.best[2 * i]!, this.best[2 * i + 1]!);
    }
  }

  /** The sum of the first lines. */
  prefix(lines: number): number {
    let sum = 0;
    for (let i = lines; i > 0; i &= i - 1) {
      sum += this.sums[i]!;
    }
    return sum;
  }

  /** The first position whose running total reaches the target, or the capacity. */
  reaching(target: number): number {
    let position = 0;
    for (let step = this.capacity; step > 0; step >>= 1) {
      if (position + step <= this.capacity && this.sums[position + step]! < target) {
        position += step;
        target -= this.sums[position]!;
      }
    }
    return position;
  }

  argMax(from: number, to: number): number {
    let best = from;
    for (let low = from + this.capacity, high = to + this.capacity; low < high; low >>= 1, high >>= 1) {
      if (low & 1) {
        best = this.better(best, this.best[low++]!);
      }
      if (high & 1) {
        best = this.better(best, this.best[--high]!);
      }
    }
    return best;
  }

  private better(a: number, b: number): number {
    const difference = this.values[a]! - this.values[b]!;
    return difference > 0 || (difference === 0 && a < b) ? a : b;
  }
}

/** Counts the occurrences of one pattern, overlapping ones included, with KMP. */
class Matcher {
  private readonly pattern: string;
  private readonly pi = [0];

  constructor(pattern: string) {
    this.pattern = pattern;
    for (let i = 1, k = 0; i < pattern.length; i++) {
      while (k > 0 && pattern[i] !== pattern[k]) {
        k = this.pi[k - 1]!;
      }
      if (pattern[i] === pattern[k]) {
        k++;
      }
      this.pi.push(k);
    }
  }

  count(line: string): number {
    const { pattern, pi } = this;
    let found = 0;
    for (let i = 0, k = 0; i < line.length; i++) {
      while (k > 0 && line[i] !== pattern[k]) {
        k = pi[k - 1]!;
      }
      if (line[i] === pattern[k]) {
        k++;
      }
      if (k === pattern.length) {
        found++;
        k = pi[k - 1]!;
      }
    }
    return found;
  }
}

/** An editable log that answers range questions about the patterns it watches. */
export class LogIndex {
  private readonly lines: string[] = [];
  private capacity = 16;
  private readonly watches = new Map<string, { matcher: Matcher; counts: Counts }>();

  /** Starts counting a pattern, in the lines already there too. */
  watch(pattern: string): void {
    if (pattern === "") {
      throw new RangeError("empty pattern");
    }
    if (!this.watches.has(pattern)) {
      const matcher = new Matcher(pattern);
      const counts = new Counts(this.lines.map((line) => matcher.count(line)), this.capacity);
      this.watches.set(pattern, { matcher, counts });
    }
  }

  /** Adds a line at the end and returns its number, counting from 0. */
  append(line: string): number {
    checkLine(line);
    if (this.lines.length === this.capacity) {
      this.capacity *= 2;
      this.watches.forEach((watch) => (watch.counts = watch.counts.grown()));
    }
    const number = this.lines.push(line) - 1;
    this.recount(number);
    return number;
  }

  /** Replaces the text of a line. */
  replace(number: number, line: string): void {
    this.checkNumber(number);
    checkLine(line);
    this.lines[number] = line;
    this.recount(number);
  }

  /** The number of lines. */
  get length(): number {
    return this.lines.length;
  }

  /** The text of a line. */
  line(number: number): string {
    this.checkNumber(number);
    return this.lines[number]!;
  }

  /** The occurrences of a watched pattern in the lines [from, to). */
  count(pattern: string, from: number, to: number): number {
    const counts = this.watched(pattern);
    this.checkRange(from, to);
    return counts.prefix(to) - counts.prefix(from);
  }

  /** The first line at or after from that contains the pattern, or -1. */
  firstLineWith(pattern: string, from: number): number {
    const counts = this.watched(pattern);
    this.checkRange(from, this.length);
    const line = counts.reaching(counts.prefix(from) + 1);
    return line < this.length ? line : -1;
  }

  /** The line of [from, to) with the most occurrences, the first one on ties. */
  busiestLine(pattern: string, from: number, to: number): number {
    const counts = this.watched(pattern);
    this.checkRange(from, to);
    if (from === to) {
      throw new RangeError("empty range");
    }
    return counts.argMax(from, to);
  }

  private recount(number: number): void {
    for (const { matcher, counts } of this.watches.values()) {
      counts.set(number, matcher.count(this.lines[number]!));
    }
  }

  private watched(pattern: string): Counts {
    const watch = this.watches.get(pattern);
    if (!watch) {
      throw new RangeError(`not watched: "${pattern}"`);
    }
    return watch.counts;
  }

  private checkNumber(number: number): void {
    if (!(number in this.lines)) {
      throw new RangeError(`no line ${number} in a log of ${this.length} lines`);
    }
  }

  private checkRange(from: number, to: number): void {
    if (!(0 <= from && from <= to && to <= this.length)) {
      throw new RangeError(`bad range [${from}, ${to}) in a log of ${this.length} lines`);
    }
  }
}

function checkLine(line: string): void {
  if (line.includes("\n")) {
    throw new RangeError("a line cannot contain a line break");
  }
}

export type Interval = readonly [start: number, end: number];

/** The most half-open intervals [start, end) that do not overlap. */
export function maxNonOverlapping(intervals: readonly Interval[]): number {
  checkIntervals(intervals);
  let count = 0;
  let lastEnd = -Infinity;
  for (const [start, end] of intervals.toSorted((a, b) => a[1] - b[1])) {
    if (start >= lastEnd) {
      count++;
      lastEnd = end;
    }
  }
  return count;
}

/** The fewest rooms that hold every half-open meeting [start, end). */
export function minRooms(meetings: readonly Interval[]): number {
  checkIntervals(meetings);
  const starts = meetings.map(([start]) => start).sort((a, b) => a - b);
  const ends = meetings.map(([, end]) => end).sort((a, b) => a - b);
  let rooms = 0; // a new one opens only when no meeting has ended
  let ended = 0;
  for (const start of starts) {
    if (ends[ended]! <= start) {
      ended++;
    } else {
      rooms++;
    }
  }
  return rooms;
}

/** The fewest arrows that burst every closed balloon [x1, x2]. */
export function minArrows(balloons: readonly Interval[]): number {
  checkIntervals(balloons, { closed: true });
  let arrows = 0;
  let arrow = -Infinity;
  for (const [start, end] of balloons.toSorted((a, b) => a[1] - b[1])) {
    if (start > arrow) {
      arrows++;
      arrow = end;
    }
  }
  return arrows;
}

/** The smallest number left after removing exactly k digits. */
export function removeKDigits(number: string, k: number): string {
  if (!(k >= 0 && k <= number.length)) {
    throw new RangeError(`cannot remove ${k} of ${number.length} digits`);
  }
  if (/[^0-9]/.test(number)) {
    throw new RangeError("not a number");
  }
  const kept: string[] = [];
  let left = k;
  for (const digit of number) {
    while (left > 0 && kept.length > 0 && kept.at(-1)! > digit) {
      kept.pop();
      left--;
    }
    kept.push(digit);
  }
  return kept.slice(0, number.length - k).join("").replace(/^0+/, "") || "0";
}

/** The value that appears once when every other appears twice. */
export function singleNumber(values: Iterable<number>): number {
  let result = 0;
  for (const value of values) {
    result ^= value;
  }
  return result;
}

/** The smallest integer above x with the same number of 1 bits, both in 32 bits. */
export function nextSameBitCount(x: number): number {
  if (!Number.isInteger(x) || x < 1 || x >= 2 ** 32) {
    throw new RangeError(`${x} is not an integer from 1 to 2^32 - 1`);
  }
  const lowest = (x & -x) >>> 0; // the lowest 1 bit
  const ripple = x + lowest; // carries the lowest block of 1s into the first 0 above it
  if (ripple >= 2 ** 32) {
    throw new RangeError(`no larger 32-bit integer has as many 1 bits as ${x}`);
  }
  const ones = ((x ^ ripple) >>> 2) / lowest; // the 1s that must move back to the bottom
  return (ripple | ones) >>> 0;
}

/** The cheapest way to give n workers one of n jobs each, n at most 16. */
export function minAssignmentCost(cost: readonly (readonly number[])[]): number {
  const n = cost.length;
  if (n > 16 || cost.some((row) => row.length !== n)) {
    throw new RangeError("need a square matrix of at most 16 rows");
  }
  // each entry is a set of jobs that are taken, by the first workers
  let layer = new Map([[0, 0]]);
  for (const row of cost) {
    const next = new Map<number, number>();
    for (const [mask, soFar] of layer) {
      for (let job = 0; job < n; job++) {
        const taken = mask | (1 << job);
        if (taken !== mask) {
          next.set(taken, Math.min(next.get(taken) ?? Infinity, soFar + row[job]!));
        }
      }
    }
    layer = next;
  }
  return layer.get((1 << n) - 1)!;
}

function checkIntervals(intervals: readonly Interval[], { closed = false } = {}): void {
  for (const [start, end] of intervals) {
    if (!(closed ? start <= end : start < end)) {
      throw new RangeError(`bad interval [${start}, ${end}]`);
    }
  }
}

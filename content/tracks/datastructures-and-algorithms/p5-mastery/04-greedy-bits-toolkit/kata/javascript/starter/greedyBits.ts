export type Interval = readonly [start: number, end: number];

/** The most half-open intervals [start, end) that do not overlap. */
export function maxNonOverlapping(intervals: readonly Interval[]): number {
  throw new Error("todo max non-overlapping");
}

/** The fewest rooms that hold every half-open meeting [start, end). */
export function minRooms(meetings: readonly Interval[]): number {
  throw new Error("todo min rooms");
}

/** The fewest arrows that burst every closed balloon [x1, x2]. */
export function minArrows(balloons: readonly Interval[]): number {
  throw new Error("todo min arrows");
}

/** The smallest number left after removing exactly k digits. */
export function removeKDigits(number: string, k: number): string {
  throw new Error("todo remove k digits");
}

/** The value that appears once when every other appears twice. */
export function singleNumber(values: Iterable<number>): number {
  throw new Error("todo single number");
}

/** The smallest integer above x with the same number of 1 bits, both in 32 bits. */
export function nextSameBitCount(x: number): number {
  throw new Error("todo next same bit count");
}

/** The cheapest way to give n workers one of n jobs each, n at most 16. */
export function minAssignmentCost(cost: readonly (readonly number[])[]): number {
  throw new Error("todo min assignment cost");
}

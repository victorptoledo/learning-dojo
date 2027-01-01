/** The first index whose value is at least the target. */
export function lowerBound(sorted: readonly number[], target: number): number {
  let lo = 0;
  let hi = sorted.length; // the answer is in [lo, hi]
  while (lo < hi) {
    const mid = middle(lo, hi);
    if (sorted[mid]! < target) {
      lo = mid + 1;
    } else {
      hi = mid;
    }
  }
  return lo;
}

/** The index of the target in a rotated ascending array, or -1. */
export function searchRotated(rotated: readonly number[], target: number): number {
  let lo = 0;
  let hi = rotated.length - 1;
  while (lo <= hi) {
    const mid = middle(lo, hi);
    const [first, value, last] = [rotated[lo]!, rotated[mid]!, rotated[hi]!];
    if (value === target) {
      return mid;
    }
    const inLeft = first <= value
      ? first <= target && target < value // the left half is sorted
      : !(value < target && target <= last); // the right half is sorted
    if (inLeft) {
      hi = mid - 1;
    } else {
      lo = mid + 1;
    }
  }
  return -1;
}

/** The smallest capacity that ships everything, in order, within the days. */
export function minShipCapacity(weights: readonly number[], days: number): number {
  if (days < 1) {
    throw new RangeError("at least one day is needed");
  }
  let lo = 0;
  let hi = 0;
  for (const weight of weights) {
    lo = Math.max(lo, weight);
    hi += weight;
  }
  while (lo < hi) {
    const mid = middle(lo, hi);
    if (daysNeeded(weights, mid) <= days) {
      hi = mid;
    } else {
      lo = mid + 1;
    }
  }
  return lo;
}

/** The k-th smallest value, with k from 1. */
export function kthSmallest(values: readonly number[], k: number): number {
  if (k < 1 || k > values.length) {
    throw new RangeError(`k is not in 1..${values.length}: ${k}`);
  }
  while (true) {
    const pivot = values[Math.floor(Math.random() * values.length)]!;
    const less = values.filter((value) => value < pivot);
    const greater = values.filter((value) => value > pivot);
    const notGreater = values.length - greater.length;
    if (k <= less.length) {
      values = less;
    } else if (k > notGreater) {
      values = greater;
      k -= notGreater;
    } else {
      return pivot;
    }
  }
}

/** The number of pairs in the wrong order. */
export function countInversions(values: readonly number[]): number {
  return sortAndCount([...values], [...values], 0, values.length);
}

/** Every combination of candidates, with repetition, that sums to the target. */
export function combinationSum(candidates: readonly number[], target: number): number[][] {
  const sorted = candidates.toSorted((a, b) => a - b);
  const found: number[][] = [];
  const chosen: number[] = [];

  function backtrack(start: number, left: number): void {
    if (left === 0) {
      found.push([...chosen]);
      return;
    }
    for (let i = start; i < sorted.length && sorted[i]! <= left; i++) {
      chosen.push(sorted[i]!);
      backtrack(i, left - sorted[i]!); // i, not i + 1: a value can be used again
      chosen.pop(); // undo the choice
    }
  }

  backtrack(0, target);
  return found;
}

function middle(lo: number, hi: number): number {
  return Math.floor((lo + hi) / 2); // `>>>` would cut a large sum to 32 bits
}

function daysNeeded(weights: readonly number[], capacity: number): number {
  let days = 1;
  let load = 0;
  for (const weight of weights) {
    if (load + weight > capacity) {
      days++;
      load = 0;
    }
    load += weight;
  }
  return days;
}

function sortAndCount(values: number[], buffer: number[], from: number, to: number): number {
  if (to - from < 2) {
    return 0;
  }
  const mid = middle(from, to);
  let count = sortAndCount(values, buffer, from, mid) + sortAndCount(values, buffer, mid, to);
  let i = from;
  let j = mid;
  for (let k = from; k < to; k++) {
    if (j === to || (i < mid && values[i]! <= values[j]!)) {
      buffer[k] = values[i++]!;
    } else {
      count += mid - i; // it jumps over everything left in the left half
      buffer[k] = values[j++]!;
    }
  }
  for (let k = from; k < to; k++) {
    values[k] = buffer[k]!;
  }
  return count;
}

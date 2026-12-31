/** The outermost pair of indexes whose values sum to the target. */
export function pairWithSum(sorted: readonly number[], target: number): [number, number] | undefined {
  let left = 0;
  let right = sorted.length - 1;
  while (left < right) {
    const sum = sorted[left]! + sorted[right]!;
    if (sum === target) {
      return [left, right];
    }
    if (sum < target) {
      left++;
    } else {
      right--;
    }
  }
  return undefined;
}

/** The length of the longest substring with no repeated character. */
export function longestUniqueRun(text: string): number {
  const lastSeen = new Map<string, number>();
  let best = 0;
  let start = 0;
  let i = 0;
  for (const char of text) {
    start = Math.max(start, (lastSeen.get(char) ?? -1) + 1);
    lastSeen.set(char, i);
    best = Math.max(best, i - start + 1);
    i++;
  }
  return best;
}

/** For every index, the first greater value to its right, or -1. */
export function nextGreater(values: readonly number[]): number[] {
  const answer = values.map(() => -1);
  const waiting: number[] = []; // indexes; their values decrease from bottom to top
  for (const [i, value] of values.entries()) {
    while (waiting.length > 0 && values[waiting.at(-1)!]! < value) {
      answer[waiting.pop()!] = value;
    }
    waiting.push(i);
  }
  return answer;
}

const PARTNER = new Map([[")", "("], ["]", "["], ["}", "{"]]);

/** Whether the brackets are balanced and properly nested. */
export function balanced(text: string): boolean {
  const open: string[] = [];
  for (const char of text) {
    if ("([{".includes(char)) {
      open.push(char);
    } else if (PARTNER.has(char) && open.pop() !== PARTNER.get(char)) {
      return false;
    }
  }
  return open.length === 0;
}

/** How many contiguous, non-empty subarrays sum to exactly k. */
export function countSubarraysWithSum(values: readonly number[], k: number): number {
  const seen = new Map([[0, 1]]);
  let prefix = 0;
  let count = 0;
  for (const value of values) {
    prefix += value;
    count += seen.get(prefix - k) ?? 0;
    seen.set(prefix, (seen.get(prefix) ?? 0) + 1);
  }
  return count;
}

/** The length of the shortest subarray with a sum of at least this, or 0. */
export function shortestWindowWithSum(positives: readonly number[], atLeast: number): number {
  let best = Infinity;
  let sum = 0;
  let left = 0;
  for (const [right, value] of positives.entries()) {
    sum += value;
    while (sum >= atLeast && left <= right) {
      best = Math.min(best, right - left + 1);
      sum -= positives[left]!;
      left++;
    }
  }
  return best === Infinity ? 0 : best;
}

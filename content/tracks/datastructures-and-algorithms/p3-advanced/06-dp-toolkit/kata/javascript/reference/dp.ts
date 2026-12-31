export const MOD = 1_000_000_007;

/** The number of paths, right or down, from corner to corner, modulo MOD. */
export function gridPaths(blocked: readonly (readonly boolean[])[]): number {
  const row = blocked[0]!.map<number>((_, c) => (c === 0 ? 1 : 0)); // as if we came into the start from above
  for (const walls of blocked) {
    let fromLeft = 0;
    walls.forEach((wall, c) => {
      fromLeft = wall ? 0 : (row[c]! + fromLeft) % MOD;
      row[c] = fromLeft;
    });
  }
  return row.at(-1)!;
}

/** The fewest insertions, deletions and substitutions that turn a into b. */
export function editDistance(a: string, b: string): number {
  if (a.length < b.length) {
    [a, b] = [b, a];
  }
  let previous = Array.from({ length: b.length + 1 }, (_, j) => j);
  for (let i = 1; i <= a.length; i++) {
    const current = [i];
    for (let j = 1; j <= b.length; j++) {
      const substitute = previous[j - 1]! + (a[i - 1] === b[j - 1] ? 0 : 1);
      current.push(Math.min(substitute, previous[j]! + 1, current[j - 1]! + 1));
    }
    previous = current;
  }
  return previous.at(-1)!;
}

/** The length of the longest strictly increasing subsequence. */
export function longestIncreasingSubsequence(values: readonly number[]): number {
  const tails: number[] = []; // tails[k]: the smallest end of an increasing run of length k + 1
  for (const value of values) {
    let lo = 0;
    let hi = tails.length;
    while (lo < hi) { // the first tail >= value
      const mid = (lo + hi) >>> 1;
      if (tails[mid]! < value) {
        lo = mid + 1;
      } else {
        hi = mid;
      }
    }
    tails[lo] = value; // replaces it, or extends the array at the end
  }
  return tails.length;
}

/** The largest total value within the capacity, each item at most once. */
export function knapsack(weights: readonly number[], values: readonly number[], capacity: number): number {
  const best = new Array<number>(capacity + 1).fill(0);
  weights.forEach((weight, item) => {
    for (let c = capacity; c >= weight; c--) { // high to low: each item once
      best[c] = Math.max(best[c]!, best[c - weight]! + values[item]!);
    }
  });
  return best[capacity]!;
}

/** The fewest coins that sum to the amount, or -1. */
export function minCoins(coins: readonly number[], amount: number): number {
  const fewest = new Array<number>(amount + 1).fill(Infinity);
  fewest[0] = 0;
  for (const coin of coins) {
    for (let a = coin; a <= amount; a++) { // low to high: each coin many times
      fewest[a] = Math.min(fewest[a]!, fewest[a - coin]! + 1);
    }
  }
  return fewest[amount] === Infinity ? -1 : fewest[amount]!;
}

/** Whether the text can be split into words. */
export function wordBreak(text: string, words: ReadonlySet<string>): boolean {
  let longest = 0;
  for (const word of words) {
    longest = Math.max(longest, word.length);
  }
  const can = [true]; // can[i]: the first i characters can be split
  for (let end = 1; end <= text.length; end++) {
    let start = Math.max(0, end - longest);
    while (start < end && !(can[start] && words.has(text.slice(start, end)))) {
      start++;
    }
    can.push(start < end);
  }
  return can[text.length]!;
}

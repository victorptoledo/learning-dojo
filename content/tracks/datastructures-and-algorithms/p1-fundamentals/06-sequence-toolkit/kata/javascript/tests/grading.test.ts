import assert from "node:assert/strict";
import { test } from "node:test";
import { balanced, countSubarraysWithSum, longestUniqueRun, nextGreater, pairWithSum, shortestWindowWithSum } from "../sequences.ts";
import { within } from "./limit.ts";
import { seeded } from "./random.ts";

const BIG = 200_000;
const LIMIT = 3_000;

/** Every contiguous, non-empty subarray: slow, but obviously right. */
function subarrays<T>(values: readonly T[]): T[][] {
  return values.flatMap((_, i) => values.slice(i).map((_, length) => values.slice(i, i + length + 1)));
}

const sum = (values: readonly number[]) => values.reduce((total, value) => total + value, 0);

function randomArray(random: (n: number) => number, low: number, high: number): number[] {
  return Array.from({ length: random(12) }, () => low + random(high - low + 1));
}

// ---- small inputs against slow answers ----

test("pairWithSum matches on small random inputs", () => {
  const random = seeded(1);
  for (let round = 0; round < 500; round++) {
    const values = randomArray(random, -10, 9).sort((a, b) => a - b);
    const target = random(30) - 15;
    let expected: [number, number] | undefined;
    for (let i = values.length - 1; i >= 0; i--) {
      const j = values.lastIndexOf(target - values[i]!);
      if (j > i) expected = [i, j];
    }
    assert.deepEqual(pairWithSum(values, target), expected, `${values} → ${target}`);
  }
  assert.equal(pairWithSum([], 3), undefined);
  assert.equal(pairWithSum([4], 8), undefined);
});

test("longestUniqueRun matches on small random inputs", () => {
  const random = seeded(2);
  for (const [text, expected] of [["", 0], ["aaaa", 1], ["pwwkew", 3], ["abba", 2]] as const) {
    assert.equal(longestUniqueRun(text), expected, text);
  }
  for (let round = 0; round < 500; round++) {
    const chars = Array.from({ length: random(15) }, () => "abcde".charAt(random(5)));
    const unique = subarrays(chars).filter((run) => new Set(run).size === run.length);
    assert.equal(longestUniqueRun(chars.join("")), Math.max(0, ...unique.map((run) => run.length)), chars.join(""));
  }
});

test("nextGreater matches on small random inputs", () => {
  const random = seeded(3);
  for (let round = 0; round < 500; round++) {
    const values = randomArray(random, 0, 5);
    const expected = values.map((value, i) => values.slice(i).find((other) => other > value) ?? -1);
    assert.deepEqual(nextGreater(values), expected, `${values}`);
  }
});

test("balanced brackets", () => {
  for (const text of ["", "no brackets at all", "{[()()]}([])"]) assert.equal(balanced(text), true, text);
  for (const text of ["((", "))", "(]", "([)]", "}{", "a(b)c)"]) assert.equal(balanced(text), false, text);
});

test("countSubarraysWithSum matches on small random inputs", () => {
  const random = seeded(4);
  assert.equal(countSubarraysWithSum([3, -3, 3, -3], 0), 4);
  assert.equal(countSubarraysWithSum([], 0), 0);
  for (let round = 0; round < 500; round++) {
    const values = randomArray(random, -3, 3);
    const k = random(7) - 3;
    const expected = subarrays(values).filter((run) => sum(run) === k).length;
    assert.equal(countSubarraysWithSum(values, k), expected, `${values} → ${k}`);
  }
});

test("shortestWindowWithSum matches on small random inputs", () => {
  const random = seeded(5);
  assert.equal(shortestWindowWithSum([1, 1, 1], 10), 0);
  assert.equal(shortestWindowWithSum([1, 9, 1], 9), 1);
  for (let round = 0; round < 500; round++) {
    const values = randomArray(random, 1, 7);
    const atLeast = 1 + random(30);
    const lengths = subarrays(values).filter((run) => sum(run) >= atLeast).map((run) => run.length);
    const expected = lengths.length > 0 ? Math.min(...lengths) : 0;
    assert.equal(shortestWindowWithSum(values, atLeast), expected, `${values} → ${atLeast}`);
  }
});

// ---- large inputs: only linear answers finish in time ----

test("a large pairWithSum is linear", () => {
  const evens = Array.from({ length: BIG }, (_, i) => 2 * i);
  assert.equal(within(LIMIT, () => pairWithSum(evens, 1)), undefined, "every sum is even");
  assert.deepEqual(within(LIMIT, () => pairWithSum(evens, 4 * BIG - 6)), [BIG - 2, BIG - 1]);
});

test("a large longestUniqueRun is linear", () => {
  const repeated = Array.from({ length: BIG }, (_, i) => String.fromCharCode(65 + (i % 50))).join("");
  const distinct = Array.from({ length: 50_000 }, (_, i) => String.fromCharCode(0x100 + i)).join("");
  assert.equal(within(LIMIT, () => longestUniqueRun(repeated)), 50);
  assert.equal(within(LIMIT, () => longestUniqueRun(distinct)), 50_000);
});

test("a large nextGreater is linear", () => {
  const decreasing = Array.from({ length: BIG }, (_, i) => BIG - i);
  decreasing[BIG - 1] = BIG + 1;
  const answer = within(LIMIT, () => nextGreater(decreasing));
  assert.equal(answer[0], BIG + 1);
  assert.equal(answer[BIG - 1], -1);
});

test("a large balanced is linear", () => {
  assert.equal(within(LIMIT, () => balanced("([{".repeat(BIG) + "}])".repeat(BIG))), true);
});

test("a large countSubarraysWithSum is linear", () => {
  const zeros = Array.from({ length: BIG }, () => 0);
  assert.equal(within(LIMIT, () => countSubarraysWithSum(zeros, 0)), (BIG * (BIG + 1)) / 2);
});

test("a large shortestWindowWithSum is linear", () => {
  const ones = Array.from({ length: BIG }, () => 1);
  ones[BIG - 1] = 1_000;
  assert.equal(within(LIMIT, () => shortestWindowWithSum(ones, 1_000)), 1);
  assert.equal(within(LIMIT, () => shortestWindowWithSum(ones, BIG / 2 + 999)), BIG / 2);
});

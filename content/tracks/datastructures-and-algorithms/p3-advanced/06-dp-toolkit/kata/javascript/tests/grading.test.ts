import assert from "node:assert/strict";
import { test } from "node:test";
import { MOD, editDistance, gridPaths, knapsack, longestIncreasingSubsequence, minCoins, wordBreak } from "../dp.ts";
import { within } from "./limit.ts";
import { seeded } from "./random.ts";

const LIMIT = 4_000;

type Random = (n: number) => number;

const grid = (rows: number, columns: number, wall: (row: number) => boolean = () => false) =>
  Array.from({ length: rows }, (_, row) => Array.from({ length: columns }, () => wall(row)));

const numbers = (random: Random, length: number, low: number, high: number) =>
  Array.from({ length }, () => low + random(high - low));

const randomText = (random: Random, length: number) =>
  Array.from({ length }, () => "abc"[random(3)]).join("");

const sum = (values: number[]) => values.reduce((a, b) => a + b, 0);

// ---- brute force references for small inputs ----

function slowPaths(blocked: boolean[][], r = 0, c = 0): number {
  if (blocked[r]?.[c] !== false) return 0; // blocked or outside
  if (r === blocked.length - 1 && c === blocked[r]!.length - 1) return 1;
  return slowPaths(blocked, r + 1, c) + slowPaths(blocked, r, c + 1);
}

function slowEdit(a: string, b: string): number {
  if (a === "" || b === "") return a.length + b.length;
  const [restA, restB] = [a.slice(1), b.slice(1)];
  if (a[0] === b[0]) return slowEdit(restA, restB);
  return 1 + Math.min(slowEdit(restA, restB), slowEdit(restA, b), slowEdit(a, restB));
}

function slowLis([first, ...rest]: number[], last = -Infinity): number {
  if (first === undefined) return 0;
  const without = slowLis(rest, last);
  return first > last ? Math.max(without, 1 + slowLis(rest, first)) : without;
}

function slowKnapsack(weights: number[], values: number[], capacity: number): number {
  if (weights.length === 0) return 0;
  const without = slowKnapsack(weights.slice(1), values.slice(1), capacity);
  if (weights[0]! > capacity) return without;
  return Math.max(without, values[0]! + slowKnapsack(weights.slice(1), values.slice(1), capacity - weights[0]!));
}

function slowCoins(coins: number[], amount: number): number {
  if (amount === 0) return 0;
  return Math.min(Infinity, ...coins.filter((c) => c <= amount).map((c) => 1 + slowCoins(coins, amount - c)));
}

function slowBreak(text: string, words: Set<string>): boolean {
  return text === "" || [...words].some((word) => text.startsWith(word) && slowBreak(text.slice(word.length), words));
}

// ---- small inputs ----

test("gridPaths matches brute force", () => {
  const random = seeded(61);
  for (let round = 0; round < 300; round++) {
    const blocked = grid(1 + random(6), 1 + random(6)).map((row) => row.map(() => random(4) === 0));
    assert.equal(gridPaths(blocked), slowPaths(blocked), JSON.stringify(blocked));
  }
  assert.equal(gridPaths([[false]]), 1);
  assert.equal(gridPaths([[true]]), 0);
});

test("editDistance matches brute force", () => {
  const random = seeded(62);
  for (let round = 0; round < 300; round++) {
    const [a, b] = [randomText(random, random(7)), randomText(random, random(7))];
    assert.equal(editDistance(a, b), slowEdit(a, b), `${a} → ${b}`);
  }
  assert.equal(editDistance("", ""), 0);
});

test("longestIncreasingSubsequence matches brute force", () => {
  const random = seeded(63);
  for (let round = 0; round < 300; round++) {
    const values = numbers(random, random(12), 0, 6);
    assert.equal(longestIncreasingSubsequence(values), slowLis(values), `${values}`);
  }
  assert.equal(longestIncreasingSubsequence([5, 5, 5]), 1, "strictly increasing");
});

test("knapsack matches brute force", () => {
  const random = seeded(64);
  for (let round = 0; round < 300; round++) {
    const length = random(10);
    const [weights, values] = [numbers(random, length, 0, 10), numbers(random, length, 0, 20)];
    const capacity = random(30);
    const expected = slowKnapsack(weights, values, capacity);
    assert.equal(knapsack(weights, values, capacity), expected, `${weights} worth ${values} in ${capacity}`);
  }
});

test("minCoins matches brute force and beats greedy", () => {
  const random = seeded(65);
  for (let round = 0; round < 300; round++) {
    const coins = [...new Set(numbers(random, 1 + random(3), 2, 9))];
    const amount = random(20);
    const expected = slowCoins(coins, amount);
    assert.equal(minCoins(coins, amount), expected === Infinity ? -1 : expected, `${coins} for ${amount}`);
  }
  assert.equal(minCoins([1, 3, 4], 6), 2);
  assert.equal(minCoins([2], 3), -1);
  assert.equal(minCoins([7], 0), 0);
});

test("wordBreak matches brute force", () => {
  const random = seeded(66);
  for (let round = 0; round < 300; round++) {
    const words = new Set([1, 2, 3].map(() => randomText(random, 1 + random(3))));
    const text = randomText(random, random(11));
    assert.equal(wordBreak(text, words), slowBreak(text, words), `${text} with ${[...words]}`);
  }
  assert.equal(wordBreak("", new Set(["a"])), true);
  assert.equal(wordBreak("a", new Set()), false);
});

// ---- large inputs ----

test("a large open grid needs a table", () => {
  const paths = within(LIMIT, () => gridPaths(grid(1_500, 1_500)));
  assert.ok(paths > 0 && paths < MOD);
  assert.equal(within(LIMIT, () => gridPaths(grid(1_500, 1_500, (row) => row === 700))), 0);
  assert.equal(within(LIMIT, () => gridPaths(grid(2, 2_000))), 2_000);
});

test("long strings have an edit distance", () => {
  const a = randomText(seeded(67), 3_000);
  const b = [...a].map((c, i) => (i % 100 === 0 ? "z" : c)).join(""); // 30 substitutions
  assert.equal(within(LIMIT, () => editDistance(a, b)), 30);
  assert.equal(within(LIMIT, () => editDistance(a, "")), 3_000);
});

test("the subsequence of two hundred thousand values takes O(n log n)", () => {
  const size = 200_000;
  const increasing = Array.from({ length: size }, (_, i) => i);
  const zigzag = increasing.map((i) => (i % 2 === 0 ? i : i - 2));
  assert.equal(within(LIMIT, () => longestIncreasingSubsequence(increasing)), size);
  const length = within(LIMIT, () => longestIncreasingSubsequence(zigzag));
  assert.ok(length === size / 2 || length === size / 2 + 1, `${length}`);
});

test("knapsack and coins with large capacities", () => {
  const random = seeded(68);
  const [weights, values] = [numbers(random, 200, 1, 1_000), numbers(random, 200, 1, 1_000)];
  const best = within(LIMIT, () => knapsack(weights, values, 50_000));
  assert.ok(best > 0 && best <= sum(values));
  assert.equal(within(LIMIT, () => knapsack(weights, values, sum(weights))), sum(values), "everything fits");
  const coins = [7, 11, 13, 101, 997, 2_003, 5_003, 10_007];
  assert.equal(within(LIMIT, () => minCoins(coins, 1_000_700)), 100);
});

test("wordBreak with many overlapping splits", () => {
  const words = new Set(Array.from({ length: 20 }, (_, i) => "a".repeat(i + 1)));
  assert.equal(within(LIMIT, () => wordBreak("a".repeat(3_000), words)), true);
  assert.equal(within(LIMIT, () => wordBreak(`${"a".repeat(3_000)}b`, words)), false);
});

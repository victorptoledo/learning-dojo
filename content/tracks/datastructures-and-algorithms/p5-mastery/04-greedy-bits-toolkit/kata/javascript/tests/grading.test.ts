import assert from "node:assert/strict";
import { test } from "node:test";
import { type Interval, maxNonOverlapping, minArrows, minAssignmentCost, minRooms, nextSameBitCount, removeKDigits, singleNumber } from "../greedyBits.ts";
import { within } from "./limit.ts";
import { seeded } from "./random.ts";

const LIMIT = 6_000;

type Random = (n: number) => number;

function randomIntervals(random: Random, count: number, span: number, shortest: number): Interval[] {
  return Array.from({ length: count }, () => {
    const start = random(2 * span) - span;
    return [start, start + shortest + random(Math.floor(span / 2))];
  });
}

function subsets<T>(items: readonly T[]): T[][] {
  return items.reduce<T[][]>((all, item) => [...all, ...all.map((chosen) => [...chosen, item])], [[]]);
}

test("maxNonOverlapping matches brute force", () => {
  const random = seeded(11);
  const disjoint = (chosen: Interval[]) =>
    chosen.every((a, i) => chosen.slice(i + 1).every((b) => a[1] <= b[0] || b[1] <= a[0]));
  for (let round = 0; round < 300; round++) {
    const intervals = randomIntervals(random, random(9), 10, 1);
    const expected = Math.max(...subsets(intervals).filter(disjoint).map((chosen) => chosen.length));
    assert.equal(maxNonOverlapping(intervals), expected, JSON.stringify(intervals));
  }
  assert.equal(maxNonOverlapping([]), 0);
  assert.equal(maxNonOverlapping([[1, 2], [2, 3], [3, 4]]), 3);
  assert.equal(maxNonOverlapping([[Number.MIN_SAFE_INTEGER, 0], [0, Number.MAX_SAFE_INTEGER]]), 2);
});

test("minRooms matches brute force", () => {
  const random = seeded(12);
  for (let round = 0; round < 1_000; round++) {
    const meetings = randomIntervals(random, random(12), 15, 1);
    const busy = meetings.map(([start]) => meetings.filter(([a, b]) => a <= start && start < b).length);
    assert.equal(minRooms(meetings), Math.max(0, ...busy), JSON.stringify(meetings));
  }
  assert.equal(minRooms([]), 0);
  assert.equal(minRooms([[9, 10], [10, 11], [8, 9]]), 1);
});

test("minArrows matches brute force", () => {
  const random = seeded(13);
  for (let round = 0; round < 300; round++) {
    const balloons = randomIntervals(random, random(9), 10, 0);
    // an arrow can always move right to the end of a balloon
    const bursts = subsets(balloons.map(([, end]) => end))
      .filter((arrows) => balloons.every(([a, b]) => arrows.some((x) => a <= x && x <= b)));
    assert.equal(minArrows(balloons), Math.min(...bursts.map((arrows) => arrows.length)), JSON.stringify(balloons));
  }
  assert.equal(minArrows([[1, 2], [2, 3]]), 1);
  assert.equal(minArrows([[4, 4]]), 1);
  assert.equal(minArrows([[-1e15, -1e15], [1e15, 1e15]]), 2);
});

test("removeKDigits matches brute force", () => {
  const random = seeded(14);
  for (let round = 0; round < 600; round++) {
    const digits = Array.from({ length: 1 + random(9) }, () => random(round % 2 ? 3 : 10));
    const k = random(digits.length + 1);
    const left = subsets(digits).filter((kept) => kept.length === digits.length - k);
    const expected = Math.min(...left.map((kept) => Number(kept.join(""))));
    assert.equal(removeKDigits(digits.join(""), k), String(expected), `${digits.join("")} without ${k}`);
  }
  assert.equal(removeKDigits("", 0), "0");
  assert.equal(removeKDigits("12345", 0), "12345");
  assert.equal(removeKDigits("100", 1), "0");
});

test("singleNumber", () => {
  const random = seeded(15);
  for (let round = 0; round < 300; round++) {
    const values = new Set(Array.from({ length: 1 + random(30) }, () => random(1_000) - 500));
    const [single, ...pairs] = values;
    const shuffled = [single!, ...pairs, ...pairs].map((v) => [random(1_000), v] as const).sort((a, b) => a[0] - b[0]);
    assert.equal(singleNumber(shuffled.map(([, value]) => value)), single);
  }
  assert.equal(singleNumber([7, -(2 ** 31), 7]), -(2 ** 31));
});

test("nextSameBitCount", () => {
  const ones = (x: number) => x.toString(2).replaceAll("0", "").length;
  for (let x = 1; x < 5_000; x++) {
    let expected = x + 1;
    while (ones(expected) !== ones(x)) expected++;
    assert.equal(nextSameBitCount(x), expected, `x = ${x}`);
  }
  assert.equal(nextSameBitCount(0x3fffffff), 0x5fffffff);
  assert.equal(nextSameBitCount(0x40000000), 0x80000000, "the top bit is a value too, not a sign");
  assert.equal(nextSameBitCount(0x7fffffff), 0xbfffffff);
  assert.equal(nextSameBitCount(0xbfffffff), 0xdfffffff);
  assert.equal(nextSameBitCount(0x80000001), 0x80000002);
  for (const last of [0x80000000, 0xc0000000, 0xffffffff]) {
    assert.throws(() => nextSameBitCount(last), RangeError, `${last.toString(2)} is the last one`);
  }
  for (const bad of [0, -8, 1.5, 2 ** 32, NaN]) assert.throws(() => nextSameBitCount(bad), RangeError, `${bad}`);
});

test("minAssignmentCost matches brute force", () => {
  const random = seeded(16);
  const brute = (cost: number[][], jobs: number[]): number => {
    const [row, ...rest] = cost;
    return row ? Math.min(...jobs.map((job) => row[job]! + brute(rest, jobs.filter((other) => other !== job)))) : 0;
  };
  for (let round = 0; round < 150; round++) {
    const n = random(7);
    const cost = Array.from({ length: n }, () => Array.from({ length: n }, () => random(round % 2 ? 10 : 1_000_001)));
    assert.equal(minAssignmentCost(cost), brute(cost, [...cost.keys()]), JSON.stringify(cost));
  }
});

test("bad arguments are refused", () => {
  assert.throws(() => maxNonOverlapping([[3, 3]]), RangeError);
  assert.throws(() => minRooms([[5, 1]]), RangeError);
  assert.throws(() => minRooms([[1, 2], [2, 2]]), RangeError);
  assert.throws(() => minArrows([[2, 1]]), RangeError);
  assert.throws(() => removeKDigits("12a", 1), RangeError);
  assert.throws(() => removeKDigits("1٣", 1), RangeError);
  assert.throws(() => removeKDigits("-12", 1), RangeError);
  assert.throws(() => removeKDigits("12", 3), RangeError);
  assert.throws(() => removeKDigits("12", -1), RangeError);
  assert.throws(() => minAssignmentCost([[1, 2]]), RangeError);
  assert.throws(() => minAssignmentCost([[1, 2], [1]]), RangeError);
  assert.throws(() => minAssignmentCost(Array.from({ length: 17 }, () => Array(17).fill(0))), RangeError);
});

test("arguments are not changed", () => {
  const intervals: Interval[] = [[5, 9], [1, 3], [2, 6]];
  maxNonOverlapping(intervals);
  minRooms(intervals);
  minArrows(intervals);
  assert.deepEqual(intervals, [[5, 9], [1, 3], [2, 6]]);
});

// ---- scale ----

test("large intervals and digits", () => {
  const random = seeded(17);
  const intervals = randomIntervals(random, 400_000, 1_000_000_000, 1);
  const number = Array.from({ length: 400_000 }, () => random(10)).join("");
  const [nines, ones] = ["9".repeat(200_000), "1".repeat(200_000)];
  within(LIMIT, () => {
    assert.equal(maxNonOverlapping(intervals), minArrows(intervals.map(([a, b]) => [a, b - 1])));
    assert.ok(minRooms(intervals) > 40_000);
    assert.ok(removeKDigits(number, 200_000).length <= 200_000);
    assert.ok(removeKDigits(nines + ones, 200_000) === ones);
  });
});

test("sixteen workers need a DP over subsets", () => {
  const random = seeded(18);
  const matrix = (value: (worker: number, job: number) => number) =>
    Array.from({ length: 16 }, (_, worker) => Array.from({ length: 16 }, (_, job) => value(worker, job)));
  const cost = matrix(() => 1 + random(1_000_000));
  within(LIMIT, () => {
    assert.equal(minAssignmentCost(matrix((worker, job) => (worker === job ? 0 : 1_000_000))), 0);
    const swapped = matrix((worker, job) => cost[job]![worker]!);
    assert.equal(minAssignmentCost(cost), minAssignmentCost(swapped), "workers and jobs swapped");
  });
});

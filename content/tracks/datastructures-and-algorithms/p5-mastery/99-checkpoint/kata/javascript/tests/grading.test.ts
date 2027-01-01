import assert from "node:assert/strict";
import { test } from "node:test";
import { type Archive, canonicalCodes, codeLengths, decode, encode } from "../huffman.ts";
import { within } from "./limit.ts";
import { seeded } from "./random.ts";

const LIMIT = 6_000;

type Random = (n: number) => number;

/** 256 numbers, all 0 except these. */
function table(entries: Iterable<readonly [symbol: number, value: number]>): number[] {
  const values = Array<number>(256).fill(0);
  for (const [symbol, value] of entries) values[symbol] = value;
  return values;
}

/** Huffman by sorting every tree, by weight and smallest symbol, before every merge. */
function slowLengths(frequencies: number[]): number[] {
  const lengths = table([]);
  let trees = frequencies.map((weight, symbol) => ({ weight, symbols: [symbol] })).filter(({ weight }) => weight > 0);
  if (trees.length === 1) lengths[trees[0]!.symbols[0]!] = 1;
  while (trees.length > 1) {
    trees.sort((a, b) => a.weight - b.weight || Math.min(...a.symbols) - Math.min(...b.symbols));
    const [a, b, ...rest] = trees;
    const symbols = [...a!.symbols, ...b!.symbols];
    symbols.forEach((symbol) => lengths[symbol]!++);
    trees = [...rest, { weight: a!.weight + b!.weight, symbols }];
  }
  return lengths;
}

function randomFrequencies(random: Random): number[] {
  const used = 1 + random(random(2) ? 6 : 256);
  return table(Array.from({ length: used }, () => [random(256), 1 + random(random(2) ? 4 : 1_000)] as const));
}

/** The code of each used symbol, as text. */
function words(lengths: number[]): string[] {
  const codes = canonicalCodes(lengths);
  return lengths.flatMap((length, symbol) => (length ? codes[symbol]!.toString(2).padStart(length, "0") : []));
}

test("the lengths match a slow Huffman with the same tie rule", () => {
  const random = seeded(1);
  for (let round = 0; round < 200; round++) {
    const frequencies = randomFrequencies(random);
    assert.deepEqual(codeLengths(frequencies), slowLengths(frequencies), `lengths for ${frequencies}`);
  }
  assert.deepEqual(codeLengths(Array(256).fill(7)), Array(256).fill(8));
  assert.deepEqual(codeLengths(table([])), table([]));
});

test("ties go to the tree with the smallest symbol", () => {
  // 10 and 20 merge first
  assert.deepEqual(codeLengths(table([[10, 1], [20, 1], [30, 1]])), table([[10, 2], [20, 2], [30, 1]]));
  // then {10, 20} weighs as much as 40, and holds a smaller symbol
  const frequencies = table([[10, 1], [20, 1], [30, 1], [40, 2]]);
  assert.deepEqual(codeLengths(frequencies), slowLengths(frequencies));
});

test("canonical codes follow length, then symbol", () => {
  // the example of RFC 1951, for the letters A to H
  const lengths = table([3, 3, 3, 3, 3, 2, 4, 4].map((length, i) => [65 + i, length]));
  assert.deepEqual(words(lengths), ["010", "011", "100", "101", "110", "00", "1110", "1111"]);
  assert.equal(canonicalCodes(lengths)[90], 0);
});

test("canonical codes are prefix-free", () => {
  const random = seeded(2);
  for (let round = 0; round < 100; round++) {
    const codes = words(codeLengths(randomFrequencies(random))).sort(); // a prefix would come right before
    assert.ok(codes.every((code, i) => !codes[i + 1]?.startsWith(code)), `${codes}`);
  }
});

test("bad tables are refused", () => {
  assert.equal(canonicalCodes(table([[5, 3]]))[5], 0, "an incomplete code is allowed");
  assert.throws(() => canonicalCodes(table([[1, 1], [2, 1], [3, 1]])), RangeError);
  assert.throws(() => canonicalCodes(table([[0, 53]])), RangeError);
  assert.throws(() => canonicalCodes(table([[0, -1]])), RangeError);
  assert.throws(() => canonicalCodes(Array(255).fill(0)), RangeError);
  assert.throws(() => codeLengths(Array(257).fill(1)), RangeError);
  assert.throws(() => codeLengths(table([[3, -2]])), RangeError);
});

test("round trips with an optimal number of bits", () => {
  const random = seeded(3);
  for (let round = 0; round < 300; round++) {
    const alphabet = 1 + random(round % 2 ? 3 : 256);
    const data = Uint8Array.from({ length: random(300) }, () => 255 - random(alphabet) * Math.floor(256 / alphabet));
    const frequencies = table([]);
    data.forEach((symbol) => frequencies[symbol]!++);
    const lengths = slowLengths(frequencies);
    const optimal = frequencies.reduce((sum, frequency, symbol) => sum + frequency * lengths[symbol]!, 0);
    const archive = encode(data);
    assert.equal(archive.bitCount, optimal, `bits for ${data}`);
    assert.equal(archive.bits.length, Math.ceil(optimal / 8));
    assert.deepEqual([...decode(archive)], [...data]);
  }
});

test("edge inputs", () => {
  const empty = encode(new Uint8Array());
  assert.deepEqual([empty.bitCount, empty.bits.length, decode(empty).length], [0, 0, 0]);
  const same = new Uint8Array(1_001).fill(0xe9);
  const one = encode(same);
  assert.equal(one.bitCount, 1_001);
  assert.equal(one.lengths[0xe9], 1);
  assert.deepEqual([...decode(one)], [...same]);
  const everything = Uint8Array.from({ length: 768 }, (_, i) => i);
  assert.deepEqual([...decode(encode(everything))], [...everything]);
  assert.deepEqual([...encode(Uint8Array.of(1, 2, 2)).bits], [0b0110_0000], "the padding bits are zero");
});

test("deep trees from Fibonacci frequencies", () => {
  const fibonacci = [1, 1];
  while (fibonacci.length < 45) fibonacci.push(fibonacci.at(-1)! + fibonacci.at(-2)!);
  const frequencies = table(fibonacci.entries());
  const lengths = codeLengths(frequencies);
  assert.deepEqual(lengths, slowLengths(frequencies));
  assert.deepEqual([lengths[0], lengths[44]], [44, 1]);
  assert.equal(Math.max(...canonicalCodes(lengths)), 2 ** 44 - 1);
});

test("codes longer than 32 bits are read", () => {
  const lengths = table(Array.from({ length: 40 }, (_, symbol) => [symbol, symbol + 1]));
  // the code of 39 is thirty-nine 1s and a 0
  const bits = Uint8Array.of(255, 255, 255, 255, 254, 255, 255, 255, 255, 254);
  assert.deepEqual([...decode({ lengths, bitCount: 80, bits })], [39, 39]);
});

test("damaged archives are refused", () => {
  const data = [5, 5, 5, 9, 9, 7];
  const good = encode(Uint8Array.from(data));
  assert.deepEqual([...decode(good)], data);
  const single = table([[65, 1]]);
  assert.deepEqual([...decode({ lengths: single, bitCount: 2, bits: Uint8Array.of(0) })], [65, 65]);
  const refused = (what: string, changes: Partial<Archive>) =>
    assert.throws(() => decode({ ...good, ...changes }), RangeError, what);
  refused("more bits than there are", { bitCount: 8 * good.bits.length + 1 });
  refused("a negative bit count", { bitCount: -1 });
  refused("the 2-bit code of 7 is cut", { bitCount: good.bitCount - 1 });
  refused("255 lengths", { lengths: Array(255).fill(0) });
  refused("too many short codes", { lengths: good.lengths.with(100, 1) });
  refused("the only code is 0", { lengths: single, bitCount: 2, bits: Uint8Array.of(0b0100_0000) });
  refused("bits without any code", { lengths: table([]), bitCount: 1, bits: Uint8Array.of(0) });
});

// ---- scale ----

test("twenty megabytes each way", () => {
  const random = seeded(4);
  const sample = Array.from({ length: 1_000 }, (_, i) =>
    i < 500 ? 101 : i < 750 ? 116 : i < 900 ? 97 + random(26) : random(256));
  const data = Uint8Array.from({ length: 20 * 1024 * 1024 }, () => sample[random(1_000)]!);
  const archive = within(LIMIT, () => encode(data));
  assert.ok(archive.bitCount < 4 * data.length, "the skewed data compresses to less than half");
  const restored = within(LIMIT, () => decode(archive));
  assert.ok(Buffer.compare(restored, data) === 0, "the bytes changed on the way");
});

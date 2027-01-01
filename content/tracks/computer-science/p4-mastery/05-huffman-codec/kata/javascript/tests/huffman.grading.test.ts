import assert from "node:assert/strict";
import { test } from "node:test";
import { canonicalCodes, codeLengths, decode, encode, entropy, frequencies } from "../huffman.ts";
import { seeded } from "./random.ts";

const bytes = (text: string) => Uint8Array.from(text, (c) => c.charCodeAt(0));
const EMPTY = new Uint8Array();
const SAMPLE = bytes("aaaabbc");
const SAMPLE_BLOB = Uint8Array.of(2, 97, 1, 98, 2, 99, 2, 0, 0, 0, 7, 0x0a, 0xc0);

const near = (actual: number, expected: number) =>
  assert.ok(Math.abs(actual - expected) < 1e-9, `${actual} is not ${expected}`);

/** The weighted length of any Huffman code: the sum of every merge. */
function optimalCost(weights: number[]): number {
  let cost = 0;
  let heap = weights;
  while (heap.length > 1) {
    const [a, b, ...rest] = heap.toSorted((x, y) => x - y) as [number, number, ...number[]];
    cost += a + b;
    heap = [...rest, a + b];
  }
  return cost;
}

test("frequencies and entropy", () => {
  assert.deepEqual(frequencies(SAMPLE), new Map([[97, 4], [98, 2], [99, 1]]));
  assert.deepEqual(frequencies(EMPTY), new Map());
  near(entropy(EMPTY), 0);
  near(entropy(bytes("aaaa")), 0);
  near(entropy(Uint8Array.from({ length: 256 }, (_, i) => i)), 8);
  near(entropy(bytes("aabb")), 1);
  near(entropy(SAMPLE), 1.3787834934861753);
});

test("code lengths are optimal", () => {
  const random = seeded(7);
  for (let round = 0; round < 30; round++) {
    const counts = new Map<number, number>();
    const size = 2 + random(39);
    while (counts.size < size) counts.set(random(256), 1 + random(1000));
    const lengths = codeLengths(counts);
    assert.deepEqual(new Set(lengths.keys()), new Set(counts.keys()));
    let cost = 0;
    let kraft = 0;
    for (const [symbol, length] of lengths) {
      cost += counts.get(symbol)! * length;
      kraft += 2 ** -length;
    }
    assert.equal(cost, optimalCost([...counts.values()]));
    near(kraft, 1);
  }
});

test("one symbol gets one bit, and none gives an empty map", () => {
  assert.deepEqual(codeLengths(new Map([[65, 10]])), new Map([[65, 1]]));
  assert.deepEqual(codeLengths(new Map()), new Map());
});

test("canonical codes go by length, then by symbol", () => {
  assert.deepEqual(
    canonicalCodes(new Map([[5, 2], [1, 3], [9, 3], [2, 2], [7, 2]])),
    new Map([[2, "00"], [5, "01"], [7, "10"], [1, "110"], [9, "111"]]),
  );
  // 10 comes after 9: symbols are numbers, not text
  assert.deepEqual(canonicalCodes(new Map([[10, 1], [9, 1]])), new Map([[9, "0"], [10, "1"]]));
});

test("no code is the start of another", () => {
  const counts = new Map(Array.from({ length: 30 }, (_, s) => [s, s + 1]));
  const words = [...canonicalCodes(codeLengths(counts)).values()].sort();
  assert.equal(words.length, 30);
  for (let i = 1; i < words.length; i++) {
    assert.ok(!words[i]!.startsWith(words[i - 1]!), `${words[i - 1]} starts ${words[i]}`);
  }
});

test("encode writes the documented format", () => {
  assert.deepEqual(encode(SAMPLE), SAMPLE_BLOB);
  assert.deepEqual(encode(EMPTY), EMPTY);
  assert.deepEqual(encode(bytes("zzz")), Uint8Array.of(0, 122, 1, 0, 0, 0, 3, 0));
});

test("decode inverts encode", () => {
  assert.deepEqual(decode(SAMPLE_BLOB), SAMPLE);
  assert.deepEqual(decode(EMPTY), EMPTY);
  const random = seeded(42);
  const alphabet = bytes("etaoin shrdlu\n\0\u00ff");
  for (const length of [1, 2, 10, 1000, 5000]) {
    const data = Uint8Array.from({ length }, () => alphabet[random(alphabet.length)]!);
    assert.deepEqual(decode(encode(data)), data);
  }
  const everything = Uint8Array.from({ length: 768 }, (_, i) => i % 256);
  assert.deepEqual(decode(encode(everything)), everything);
});

test("decode reads a view into a larger buffer", () => {
  const larger = new Uint8Array(SAMPLE_BLOB.length + 10);
  larger.set(SAMPLE_BLOB, 5);
  assert.deepEqual(decode(larger.subarray(5, 5 + SAMPLE_BLOB.length)), SAMPLE);
});

test("the compression follows the entropy", () => {
  const text = bytes("it was the best of times, it was the worst of times, ".repeat(40));
  const blob = encode(text);
  const payloadBits = (blob.length - (1 + 2 * new Set(text).size + 4)) * 8;
  const h = entropy(text);
  assert.ok(h * text.length <= payloadBits, "no code can beat the entropy");
  assert.ok(payloadBits < (h + 1) * text.length + 8, "a Huffman code stays within one bit per symbol");
  assert.ok(blob.length < text.length * 0.6);
});

test("decode rejects damaged data", () => {
  for (const blob of [
    SAMPLE_BLOB.slice(0, 5),
    SAMPLE_BLOB.slice(0, -1),
    Uint8Array.of(1, 97, 1, 97, 1, 0, 0, 0, 1, 0),
    Uint8Array.of(1, 97, 1, 98, 0, 0, 0, 0, 1, 0),
  ]) {
    assert.throws(() => decode(blob), RangeError, String(blob));
  }
});

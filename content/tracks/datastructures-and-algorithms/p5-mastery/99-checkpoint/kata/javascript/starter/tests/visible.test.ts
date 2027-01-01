import assert from "node:assert/strict";
import { test } from "node:test";
import { canonicalCodes, codeLengths, decode, encode } from "../huffman.ts";

const [a, b, c, d] = [97, 98, 99, 100];

test("lengths and canonical codes", () => {
  const frequencies = Array<number>(256).fill(0);
  [frequencies[a], frequencies[b], frequencies[c], frequencies[d]] = [5, 2, 1, 1];
  const lengths = codeLengths(frequencies);
  assert.deepEqual([a, b, c, d].map((letter) => lengths[letter]), [1, 2, 3, 3]);
  const codes = canonicalCodes(lengths);
  assert.deepEqual([a, b, c, d].map((letter) => codes[letter]), [0b0, 0b10, 0b110, 0b111]);
});

test("bits are packed most significant first", () => {
  const archive = encode(Uint8Array.of(0, 0, 1));
  assert.equal(archive.bitCount, 3);
  assert.deepEqual([...archive.bits], [0b0010_0000]);
});

test("a round trip", () => {
  const text = "abracadabra, said the wizard 🧙";
  assert.equal(new TextDecoder().decode(decode(encode(new TextEncoder().encode(text)))), text);
});

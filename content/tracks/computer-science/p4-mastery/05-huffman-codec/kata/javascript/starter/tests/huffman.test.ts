import assert from "node:assert/strict";
import { test } from "node:test";
import { canonicalCodes, decode, encode, frequencies } from "../huffman.ts";

const bytes = (text: string) => Uint8Array.from(text, (c) => c.charCodeAt(0));

test("frequencies counts bytes", () => {
  assert.deepEqual(frequencies(bytes("abca")), new Map([[97, 2], [98, 1], [99, 1]]));
});

test("canonical codes for three symbols", () => {
  const codes = canonicalCodes(new Map([[97, 1], [98, 2], [99, 2]]));
  assert.deepEqual(codes, new Map([[97, "0"], [98, "10"], [99, "11"]]));
});

test("a round trip gives the same bytes", () => {
  assert.deepEqual(decode(encode(bytes("hello, huffman"))), bytes("hello, huffman"));
});

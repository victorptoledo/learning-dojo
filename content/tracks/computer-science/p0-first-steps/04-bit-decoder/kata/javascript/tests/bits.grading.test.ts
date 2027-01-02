import assert from "node:assert/strict";
import { test } from "node:test";
import { MalformedUtf8Error, decodeF32, decodeTwos, encodeTwos, utf8Decode, utf8Encode, wrap } from "../bits.ts";
import { seeded } from "./random.ts";
import { code, count } from "./support.ts";

const utf8 = (text: string) => new TextEncoder().encode(text);
const hex = (bytes: string) => Uint8Array.from(bytes.split(" "), (pair) => parseInt(pair, 16));
const hardware = (word: number) => new Float32Array(Uint32Array.of(word).buffer)[0]!;

test("encodeTwos writes the pattern", () => {
  const cases: [bigint, number, string][] = [
    [5n, 8, "00000101"], [-1n, 8, "11111111"], [-128n, 8, "10000000"], [127n, 8, "01111111"],
    [0n, 1, "0"], [-1n, 1, "1"], [-2n, 16, "1111111111111110"], [-(2n ** 63n), 64, "1" + "0".repeat(63)],
  ];
  for (const [value, width, bits] of cases) assert.equal(encodeTwos(value, width), bits);
});

test("encodeTwos rejects what does not fit", () => {
  const cases: [bigint, number][] = [
    [128n, 8], [-129n, 8], [1n, 1], [2n ** 31n, 32], [2n ** 63n, 64], [0n, 0], [0n, 65], [0n, 1.5],
  ];
  for (const [value, width] of cases) assert.throws(() => encodeTwos(value, width), RangeError, `${value} in ${width}`);
});

test("decodeTwos reads the pattern", () => {
  const cases: [string, bigint][] = [
    ["0", 0n], ["1", -1n], ["01111111", 127n], ["10000000", -128n],
    ["1000_0000_0000_0000_0000_0000_0000_0000", -(2n ** 31n)], ["0" + "1".repeat(63), 2n ** 63n - 1n],
  ];
  for (const [bits, value] of cases) assert.equal(decodeTwos(bits), value, bits);
});

test("decodeTwos rejects garbage", () => {
  for (const bits of ["", "_", "102", "0b101", " 1", "0".repeat(65)]) {
    assert.throws(() => decodeTwos(bits), SyntaxError, `"${bits}"`);
  }
});

test("two's complement survives a round trip", () => {
  const random = seeded(7);
  for (let round = 0; round < 500; round++) {
    const width = 2 + random(63);
    const raw = (BigInt(random(2 ** 32)) << 32n) | BigInt(random(2 ** 32));
    const value = BigInt.asIntN(width, raw);
    const bits = encodeTwos(value, width);
    assert.equal(bits.length, width);
    assert.equal(decodeTwos(bits), value);
    assert.equal(BigInt(`0b${bits}`), BigInt.asUintN(width, value));
  }
});

test("wrap matches the overflow of a fixed width", () => {
  const cases: [bigint, number, bigint][] = [
    [2n ** 31n, 32, -(2n ** 31n)], [255n, 8, -1n], [256n, 8, 0n], [3_000_000_000n, 32, -1_294_967_296n],
    [-129n, 8, 127n], [42n, 32, 42n], [1n, 1, -1n], [2n ** 64n + 5n, 64, 5n],
  ];
  for (const [value, width, wrapped] of cases) assert.equal(wrap(value, width), wrapped, `${value} in ${width}`);
});

test("decodeF32 splits normal numbers", () => {
  assert.deepEqual(decodeF32(0x3f800000), {
    sign: 0, biasedExponent: 127, fraction: 0, kind: "normal", exponent: 0, value: 1,
  });
  const tenth = decodeF32(0x3dcccccd);
  assert.deepEqual([tenth.exponent, tenth.fraction, tenth.value], [-4, 0x4ccccd, Math.fround(0.1)]);
  const minus = decodeF32(0xc0490fdb);
  assert.deepEqual([minus.sign, minus.value], [1, hardware(0xc0490fdb)]);
});

test("decodeF32 keeps the sign of zero", () => {
  assert.deepEqual(decodeF32(0), {
    sign: 0, biasedExponent: 0, fraction: 0, kind: "zero", exponent: null, value: 0,
  });
  assert.deepEqual(decodeF32(0x80000000), {
    sign: 1, biasedExponent: 0, fraction: 0, kind: "zero", exponent: null, value: -0,
  });
});

test("decodeF32 reads subnormals", () => {
  const tiny = decodeF32(1);
  assert.deepEqual([tiny.kind, tiny.exponent, tiny.value], ["subnormal", -126, 2 ** -149]);
  const largest = decodeF32(0x007fffff);
  assert.deepEqual([largest.kind, largest.value], ["subnormal", hardware(0x007fffff)]);
  const smallestNormal = decodeF32(0x00800000);
  assert.deepEqual([smallestNormal.kind, smallestNormal.value], ["normal", 2 ** -126]);
});

test("decodeF32 knows infinities and NaN", () => {
  const plus = decodeF32(0x7f800000);
  assert.deepEqual([plus.kind, plus.exponent, plus.value], ["infinity", null, Infinity]);
  assert.equal(decodeF32(0xff800000).value, -Infinity);
  for (const word of [0x7fc00000, 0x7f800001, 0xffffffff]) {
    const nan = decodeF32(word);
    assert.deepEqual([nan.kind, nan.exponent, nan.value], ["nan", null, NaN]);
  }
});

test("decodeF32 matches the hardware for random words", () => {
  const random = seeded(32);
  for (let round = 0; round < 3000; round++) {
    const word = random(2 ** 32);
    const decoded = decodeF32(word);
    const stored = decoded.sign * 2 ** 31 + decoded.biasedExponent * 2 ** 23 + decoded.fraction;
    assert.equal(stored, word);
    assert.equal(decoded.value, hardware(word), `0x${word.toString(16)}`);
  }
});

test("decodeF32 rejects words out of range", () => {
  for (const word of [-1, 2 ** 32, 0.5]) assert.throws(() => decodeF32(word), RangeError);
});

test("utf8Encode uses one to four bytes", () => {
  const cases: [number, string][] = [
    [0x41, "41"], [0, "00"], [0xe9, "c3 a9"], [0x7ff, "df bf"], [0x800, "e0 a0 80"], [0xffff, "ef bf bf"],
    [0x1f600, "f0 9f 98 80"], [0x10ffff, "f4 8f bf bf"],
  ];
  for (const [codePoint, bytes] of cases) assert.deepEqual(utf8Encode(codePoint), hex(bytes));
});

test("utf8Encode rejects what is not a scalar value", () => {
  for (const codePoint of [-1, 0x110000, 0xd800, 0xdfff]) {
    assert.throws(() => utf8Encode(codePoint), RangeError, String(codePoint));
  }
});

test("UTF-8 matches the library in both directions", () => {
  const random = seeded(8);
  const limits = [0x80, 0x800, 0xd800, 0x110000];
  for (let round = 0; round < 2000; round++) {
    const codePoint = random(limits[round % 4]!);
    if (codePoint >= 0xd800 && codePoint <= 0xdfff) continue;
    const expected = utf8(String.fromCodePoint(codePoint));
    assert.deepEqual(utf8Encode(codePoint), expected);
    assert.deepEqual(utf8Decode(expected), [codePoint]);
  }
});

test("utf8Decode reads a mixed string", () => {
  const text = "José paid 5 € 😀";
  assert.deepEqual(utf8Decode(utf8(text)), Array.from(text, (c) => c.codePointAt(0)));
  assert.deepEqual(utf8Decode(new Uint8Array()), []);
});

const MALFORMED: [bytes: string, offset: number, problem: string][] = [
  ["80", 0, "a continuation byte without a lead"], ["c3", 0, "a truncated sequence"],
  ["e2 82", 0, "a sequence truncated after two bytes"], ["c3 41", 1, "a bad continuation"],
  ["e2 82 41", 2, "a bad second continuation"], ["c0 80", 0, "an overlong NUL"],
  ["e0 80 af", 0, "an overlong slash"], ["f0 80 80 80", 0, "an overlong sequence of four bytes"],
  ["ed a0 80", 0, "a surrogate"], ["f4 90 80 80", 0, "a value above U+10FFFF"], ["ff", 0, "a byte that is never valid"],
];

for (const [bytes, offset, problem] of MALFORMED) {
  test(`utf8Decode reports the offset of ${problem}`, () => {
    assert.throws(
      () => utf8Decode(hex(`6f 6b ${bytes}`)),
      (error) => error instanceof MalformedUtf8Error && error.offset === 2 + offset,
    );
  });
}

test("structure: no shortcuts in the solution", () => {
  const source = code("bits.ts");
  const shortcuts = [
    /\bDataView\b/g, /\bFloat(16|32|64)Array\b/g, /\bfround\b/g, /\bText(En|De)coder\b/g, /\bBuffer\b/g,
    /\bas(Int|Uint)N\b/g, /\.toString\(\s*2\s*\)/g, /\bparseInt\b/g, /\bfromCodePoint\b/g, /\bencodeURIComponent\b/g,
  ];
  for (const shortcut of shortcuts) {
    assert.equal(count(source, shortcut), 0, `do the bit work yourself: bits.ts uses ${shortcut.source}`);
  }
});

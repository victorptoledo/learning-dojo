/** Bits to numbers and text: two's complement, IEEE 754 binary32 and UTF-8, by hand. */

/** The parts of a binary32 value; `exponent` is null for zero, infinity and NaN. */
export interface Float32 {
  sign: number;
  biasedExponent: number;
  fraction: number;
  kind: "zero" | "subnormal" | "normal" | "infinity" | "nan";
  exponent: number | null;
  value: number;
}

/** Bytes that are not UTF-8, with the offset of the problem. */
export class MalformedUtf8Error extends Error {
  readonly offset: number;

  constructor(problem: string, offset: number) {
    super(`${problem} at offset ${offset}`);
    this.name = "MalformedUtf8Error";
    this.offset = offset;
  }
}

/** The width-bit two's complement pattern of value, as 0 and 1 characters. */
export function encodeTwos(value: bigint, width: number): string {
  if (wrap(value, width) !== value) throw new RangeError(`${value} does not fit in ${width} bits`);
  let bits = "";
  for (let i = BigInt(width) - 1n; i >= 0n; i--) bits += (value >> i) & 1n;
  return bits;
}

/** The signed value of a two's complement pattern; underscores are ignored. */
export function decodeTwos(bits: string): bigint {
  const digits = bits.replaceAll("_", "");
  if (!/^[01]{1,64}$/.test(digits)) throw new SyntaxError(`not a bit pattern: "${bits}"`);
  let value = digits[0] === "1" ? -1n : 0n; // the sign bit fills everything above it
  for (const digit of digits) value = (value << 1n) | (digit === "1" ? 1n : 0n);
  return value;
}

/** What a signed width-bit integer holds after value overflows it. */
export function wrap(value: bigint, width: number): bigint {
  if (!Number.isInteger(width) || width < 1 || width > 64) {
    throw new RangeError(`the width must be from 1 to 64: ${width}`);
  }
  const size = 1n << BigInt(width);
  const pattern = value & (size - 1n);
  return pattern >= size >> 1n ? pattern - size : pattern;
}

/** Splits a 32-bit word into the fields of an IEEE 754 binary32 value. */
export function decodeF32(word: number): Float32 {
  if (!Number.isInteger(word) || word < 0 || word > 0xffff_ffff) throw new RangeError("a binary32 word has 32 bits");
  const sign = word >>> 31;
  const biasedExponent = (word >>> 23) & 0xff;
  const fraction = word & 0x7f_ffff;
  const factor = sign === 1 ? -1 : 1;
  const stored = { sign, biasedExponent, fraction };
  if (biasedExponent === 0xff) {
    return fraction === 0
      ? { ...stored, kind: "infinity", exponent: null, value: factor * Infinity }
      : { ...stored, kind: "nan", exponent: null, value: NaN };
  }
  if (biasedExponent === 0) {
    return fraction === 0
      ? { ...stored, kind: "zero", exponent: null, value: factor * 0 }
      : { ...stored, kind: "subnormal", exponent: -126, value: factor * fraction * 2 ** (-126 - 23) };
  }
  const exponent = biasedExponent - 127;
  const value = factor * ((1 << 23) | fraction) * 2 ** (exponent - 23);
  return { ...stored, kind: "normal", exponent, value };
}

/** The UTF-8 bytes of one Unicode scalar value. */
export function utf8Encode(codePoint: number): Uint8Array {
  if (!isScalar(codePoint)) throw new RangeError(`${codePoint} is not a Unicode scalar value`);
  if (codePoint < 0x80) return Uint8Array.of(codePoint);
  if (codePoint < 0x800) return Uint8Array.of(0xc0 | (codePoint >> 6), continuation(codePoint));
  if (codePoint < 0x10000) {
    return Uint8Array.of(0xe0 | (codePoint >> 12), continuation(codePoint >> 6), continuation(codePoint));
  }
  return Uint8Array.of(
    0xf0 | (codePoint >> 18),
    continuation(codePoint >> 12),
    continuation(codePoint >> 6),
    continuation(codePoint),
  );
}

/** The code points of UTF-8 data. */
export function utf8Decode(data: Uint8Array): number[] {
  const points: number[] = [];
  let i = 0;
  while (i < data.length) {
    const lead = data[i]!;
    if (lead < 0x80) {
      points.push(lead);
      i++;
      continue;
    }
    const shape = SHAPES.find(({ mask, marker }) => (lead & mask) === marker);
    if (!shape) throw new MalformedUtf8Error("invalid lead byte", i);
    points.push(readSequence(data, i, shape));
    i += 1 + shape.extra;
  }
  return points;
}

interface Shape {
  mask: number;
  marker: number;
  /** How many continuation bytes follow the lead byte. */
  extra: number;
  /** The smallest code point that needs this many bytes. */
  smallest: number;
}

const SHAPES: readonly Shape[] = [
  { mask: 0xe0, marker: 0xc0, extra: 1, smallest: 0x80 },
  { mask: 0xf0, marker: 0xe0, extra: 2, smallest: 0x800 },
  { mask: 0xf8, marker: 0xf0, extra: 3, smallest: 0x10000 },
];

const isScalar = (n: number) =>
  Number.isInteger(n) && n >= 0 && n <= 0x10ffff && (n < 0xd800 || n > 0xdfff);

/** The low six bits as a 10xxxxxx byte. */
const continuation = (bits: number) => 0x80 | (bits & 0x3f);

function readSequence(data: Uint8Array, start: number, { mask, extra, smallest }: Shape): number {
  const rest = data.subarray(start + 1, start + 1 + extra);
  if (rest.length < extra) throw new MalformedUtf8Error("truncated sequence", start);
  let codePoint = data[start]! & ~mask;
  for (const [i, byte] of rest.entries()) {
    if ((byte & 0xc0) !== 0x80) throw new MalformedUtf8Error("invalid continuation byte", start + 1 + i);
    codePoint = (codePoint << 6) | (byte & 0x3f);
  }
  if (codePoint < smallest) throw new MalformedUtf8Error("overlong encoding", start);
  if (!isScalar(codePoint)) throw new MalformedUtf8Error("not a Unicode scalar value", start);
  return codePoint;
}

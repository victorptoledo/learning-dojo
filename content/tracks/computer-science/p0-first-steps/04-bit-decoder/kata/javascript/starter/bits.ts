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
  throw new Error("todo write encodeTwos()");
}

/** The signed value of a two's complement pattern; underscores are ignored. */
export function decodeTwos(bits: string): bigint {
  throw new Error("todo write decodeTwos()");
}

/** What a signed width-bit integer holds after value overflows it. */
export function wrap(value: bigint, width: number): bigint {
  throw new Error("todo write wrap()");
}

/** Splits a 32-bit word into the fields of an IEEE 754 binary32 value. */
export function decodeF32(word: number): Float32 {
  throw new Error("todo write decodeF32()");
}

/** The UTF-8 bytes of one Unicode scalar value. */
export function utf8Encode(codePoint: number): Uint8Array {
  throw new Error("todo write utf8Encode()");
}

/** The code points of UTF-8 data. */
export function utf8Decode(data: Uint8Array): number[] {
  throw new Error("todo write utf8Decode()");
}

export const SYMBOLS = 256;
export const MAX_LENGTH = 52;

/** The code length of each byte value, the number of bits written and the packed bits. */
export interface Archive {
  readonly lengths: readonly number[];
  readonly bitCount: number;
  readonly bits: Uint8Array;
}

/** The Huffman code length of each byte value, 0 for the unused ones. */
export function codeLengths(frequencies: readonly number[]): number[] {
  throw new Error("todo code lengths");
}

/** The canonical code of each byte value, 0 for the unused ones. */
export function canonicalCodes(lengths: readonly number[]): number[] {
  throw new Error("todo canonical codes");
}

/** Compresses bytes into an archive. */
export function encode(data: Uint8Array): Archive {
  throw new Error("todo encode");
}

/** Restores the bytes of an archive; a damaged archive throws RangeError. */
export function decode({ lengths, bitCount, bits }: Archive): Uint8Array {
  throw new Error("todo decode");
}

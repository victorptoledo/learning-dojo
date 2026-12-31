import { MinHeap } from "./minHeap.ts";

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
  if (frequencies.length !== SYMBOLS || frequencies.some((frequency) => frequency < 0)) {
    throw new RangeError("need 256 frequencies, none below 0");
  }
  const lengths = Array<number>(SYMBOLS).fill(0);
  const trees = new MinHeap<{ weight: number; smallest: number; symbols: number[] }>(
    (a, b) => a.weight - b.weight || a.smallest - b.smallest,
  );
  frequencies.forEach((weight, symbol) => {
    if (weight > 0) {
      trees.add({ weight, smallest: symbol, symbols: [symbol] });
    }
  });
  if (trees.size === 1) {
    lengths[trees.peek()!.smallest] = 1;
  }
  while (trees.size > 1) {
    const [a, b] = [trees.poll()!, trees.poll()!];
    const symbols = [...a.symbols, ...b.symbols];
    symbols.forEach((symbol) => lengths[symbol]!++);
    trees.add({ weight: a.weight + b.weight, smallest: Math.min(a.smallest, b.smallest), symbols });
  }
  return lengths;
}

/** The canonical code of each byte value, 0 for the unused ones. */
export function canonicalCodes(lengths: readonly number[]): number[] {
  if (lengths.length !== SYMBOLS || lengths.some((length) => !(length >= 0 && length <= MAX_LENGTH))) {
    throw new RangeError(`need 256 lengths from 0 to ${MAX_LENGTH}`);
  }
  const codes = Array<number>(SYMBOLS).fill(0);
  let [code, previous] = [0, 0];
  for (const { symbol, length } of sortedSymbols(lengths)) {
    code *= 2 ** (length - previous);
    if (code >= 2 ** length) {
      throw new RangeError("the lengths do not fit in a prefix code");
    }
    codes[symbol] = code++;
    previous = length;
  }
  return codes;
}

/** Compresses bytes into an archive. */
export function encode(data: Uint8Array): Archive {
  const frequencies = Array<number>(SYMBOLS).fill(0);
  for (const symbol of data) {
    frequencies[symbol]!++;
  }
  const lengths = codeLengths(frequencies);
  const codes = canonicalCodes(lengths);
  const bitCount = frequencies.reduce((sum, frequency, symbol) => sum + frequency * lengths[symbol]!, 0);
  const bits = new Uint8Array(Math.ceil(bitCount / 8));
  let position = 0;
  let [pending, count] = [0, 0]; // the last bits, which do not fill a byte yet
  const write = (value: number, length: number) => { // at most 24 bits, to stay within 32
    pending = (pending << length) | value;
    count += length;
    while (count >= 8) {
      count -= 8;
      bits[position++] = pending >>> count; // keeps the lowest 8 bits
    }
  };
  for (const symbol of data) {
    const code = codes[symbol]!;
    let left = lengths[symbol]!;
    while (left > 24) {
      left -= 24;
      write(Math.floor(code / 2 ** left) % 2 ** 24, 24);
    }
    write(left === lengths[symbol] ? code : code % 2 ** left, left);
  }
  if (count > 0) {
    bits[position] = pending << (8 - count);
  }
  return { lengths, bitCount, bits };
}

/** Restores the bytes of an archive; a damaged archive throws RangeError. */
export function decode({ lengths, bitCount, bits }: Archive): Uint8Array {
  canonicalCodes(lengths); // refuses lengths that are not a prefix code
  if (!(bitCount >= 0 && bitCount <= 8 * bits.length)) {
    throw new RangeError(`${bitCount} bits in ${bits.length} bytes`);
  }
  // per length: the first canonical code, how many there are, and where their symbols start
  const sorted = Uint8Array.from(sortedSymbols(lengths), ({ symbol }) => symbol);
  const first = [0];
  const counts = [0];
  const offsets = [0];
  for (let length = 1; length <= Math.max(...lengths); length++) {
    first.push((first[length - 1]! + counts[length - 1]!) * 2);
    offsets.push(offsets[length - 1]! + counts[length - 1]!);
    counts.push(lengths.filter((other) => other === length).length);
  }
  // ... then, for each bit:
  const data = new Uint8Array(bitCount); // the shortest code has one bit
  let size = 0;
  let [code, length] = [0, 0];
  for (let i = 0; i < bitCount; i++) {
    if (++length === first.length) {
      throw new RangeError("bits that match no code");
    }
    code = code * 2 + ((bits[i >>> 3]! >>> (7 - (i & 7))) & 1);
    const index = code - first[length]!;
    if (index < counts[length]!) {
      data[size++] = sorted[offsets[length]! + index]!;
      code = length = 0;
    }
  }
  if (length > 0) {
    throw new RangeError("the bits end in the middle of a code");
  }
  return data.slice(0, size);
}

/** The byte values that are used, by code length and then by value. */
function sortedSymbols(lengths: readonly number[]): { symbol: number; length: number }[] {
  return lengths
    .map((length, symbol) => ({ symbol, length }))
    .filter(({ length }) => length > 0)
    .sort((a, b) => a.length - b.length || a.symbol - b.symbol);
}

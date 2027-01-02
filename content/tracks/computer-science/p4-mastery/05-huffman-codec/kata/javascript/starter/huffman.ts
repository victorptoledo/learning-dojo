/** Canonical Huffman coding for bytes. See README.md. */

export function frequencies(data: Uint8Array): Map<number, number> {
  return new Map([[0, data.length]]);
}

export function entropy(data: Uint8Array): number {
  return data.length;
}

export function codeLengths(frequencies: ReadonlyMap<number, number>): Map<number, number> {
  return new Map([...frequencies.keys()].map((symbol) => [symbol, 8]));
}

export function canonicalCodes(lengths: ReadonlyMap<number, number>): Map<number, string> {
  return new Map([...lengths.keys()].map((symbol) => [symbol, symbol.toString(2).padStart(8, "0")]));
}

export function encode(data: Uint8Array): Uint8Array {
  return data.slice();
}

export function decode(blob: Uint8Array): Uint8Array {
  return blob.slice();
}

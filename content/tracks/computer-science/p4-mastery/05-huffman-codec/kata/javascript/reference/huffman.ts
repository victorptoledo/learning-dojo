/** Canonical Huffman coding for bytes. See README.md. */

export function frequencies(data: Uint8Array): Map<number, number> {
  const counts = new Map<number, number>();
  for (const byte of data) counts.set(byte, (counts.get(byte) ?? 0) + 1);
  return counts;
}

export function entropy(data: Uint8Array): number {
  let bits = 0;
  for (const count of frequencies(data).values()) {
    const p = count / data.length;
    bits -= p * Math.log2(p);
  }
  return bits;
}

export function codeLengths(frequencies: ReadonlyMap<number, number>): Map<number, number> {
  if (frequencies.size === 1) return new Map([...frequencies.keys()].map((symbol) => [symbol, 1]));
  const lengths = new Map<number, number>();
  let subtrees = [...frequencies].map(([symbol, weight]) => ({ weight, symbols: [symbol] }));
  while (subtrees.length > 1) {
    subtrees.sort((a, b) => a.weight - b.weight);
    const [first, second, ...rest] = subtrees as [Subtree, Subtree, ...Subtree[]];
    const symbols = [...first.symbols, ...second.symbols];
    for (const symbol of symbols) lengths.set(symbol, (lengths.get(symbol) ?? 0) + 1);
    subtrees = [...rest, { weight: first.weight + second.weight, symbols }];
  }
  return lengths;
}

export function canonicalCodes(lengths: ReadonlyMap<number, number>): Map<number, string> {
  const codes = new Map<number, string>();
  let code = 0;
  let previous = 0;
  for (const [symbol, length] of [...lengths].sort((a, b) => a[1] - b[1] || a[0] - b[0])) {
    code <<= length - previous;
    codes.set(symbol, code.toString(2).padStart(length, "0"));
    code++;
    previous = length;
  }
  return codes;
}

export function encode(data: Uint8Array): Uint8Array {
  if (data.length === 0) return new Uint8Array();
  const lengths = codeLengths(frequencies(data));
  const codes = canonicalCodes(lengths);
  const table = [...lengths].sort((a, b) => a[0] - b[0]).flat();
  const size = [24, 16, 8, 0].map((shift) => data.length >>> shift);
  const payload: number[] = [];
  let used = 0;
  for (const byte of data) {
    for (const bit of codes.get(byte)!) {
      if (used % 8 === 0) payload.push(0);
      if (bit === "1") payload[payload.length - 1]! |= 0x80 >> (used % 8);
      used++;
    }
  }
  return Uint8Array.from([lengths.size - 1, ...table, ...size].concat(payload));
}

export function decode(blob: Uint8Array): Uint8Array {
  if (blob.length === 0) return new Uint8Array();
  const header = 1 + 2 * (blob[0]! + 1);
  if (blob.length < header + 4) throw new RangeError("truncated header");
  const lengths = readTable(blob.subarray(1, header));
  const size = new DataView(blob.buffer, blob.byteOffset).getUint32(header);
  // turn the table around: from the bits of a code to its symbol
  const symbols = new Map([...canonicalCodes(lengths)].map(([symbol, code]) => [code, symbol]));
  const out: number[] = [];
  let bits = "";
  for (const byte of blob.subarray(header + 4)) {
    for (let mask = 0x80; mask > 0; mask >>= 1) {
      bits += byte & mask ? "1" : "0";
      const symbol = symbols.get(bits);
      if (symbol === undefined) continue;
      out.push(symbol);
      bits = "";
      if (out.length === size) return Uint8Array.from(out); // what is left is padding
    }
  }
  throw new RangeError("truncated data");
}

interface Subtree {
  weight: number;
  symbols: number[];
}

function readTable(table: Uint8Array): Map<number, number> {
  const lengths = new Map<number, number>();
  for (let i = 0; i < table.length; i += 2) {
    const symbol = table[i]!;
    const length = table[i + 1]!;
    if (length === 0 || lengths.has(symbol)) throw new RangeError("bad code table");
    lengths.set(symbol, length);
  }
  return lengths;
}

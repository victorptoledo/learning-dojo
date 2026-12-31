import { hash128 } from "./hashing.ts";

/** A Bloom filter (the Bloom Filter kata, solved). */
export class BloomFilter {
  private readonly size: number;
  private readonly hashes: number;
  private readonly bits: Uint8Array;

  constructor(bits: number, hashes: number) {
    this.size = bits;
    this.hashes = hashes;
    this.bits = new Uint8Array(Math.ceil(bits / 8));
  }

  static forCapacity(expectedItems: number, falsePositiveRate: number): BloomFilter {
    const bits = Math.ceil((-expectedItems * Math.log(falsePositiveRate)) / Math.LN2 ** 2);
    return new BloomFilter(bits, Math.max(1, Math.round((bits / expectedItems) * Math.LN2)));
  }

  add(item: string): void {
    for (const p of this.positions(item)) {
      this.bits[p >> 3]! |= 1 << (p & 7);
    }
  }

  mightContain(item: string): boolean {
    return this.positions(item).every((p) => (this.bits[p >> 3]! & (1 << (p & 7))) !== 0);
  }

  private positions(item: string): number[] {
    const [h1, h2] = hash128(item);
    const size = BigInt(this.size);
    return Array.from({ length: this.hashes }, (_, i) => Number((h1 + BigInt(i) * h2) % size));
  }
}

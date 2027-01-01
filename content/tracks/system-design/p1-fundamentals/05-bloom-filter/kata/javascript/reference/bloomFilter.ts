import { hash128 } from "./hashing.ts";

/** A Bloom filter: no false negatives, a tunable rate of false positives. */
export class BloomFilter {
  private readonly size: number;
  private readonly hashes: number;
  private readonly bits: Uint8Array;
  private added = 0;

  constructor(bits: number, hashes: number) {
    if (bits < 1 || hashes < 1) {
      throw new RangeError("a filter needs at least one bit and one hash");
    }
    this.size = bits;
    this.hashes = hashes;
    this.bits = new Uint8Array(Math.ceil(bits / 8));
  }

  /** A filter sized for this many items at this false-positive rate. */
  static forCapacity(expectedItems: number, falsePositiveRate: number): BloomFilter {
    if (expectedItems < 1) {
      throw new RangeError("expect at least one item");
    }
    if (!(falsePositiveRate > 0 && falsePositiveRate < 1)) {
      throw new RangeError("the false-positive rate must be between 0 and 1");
    }
    const bits = Math.ceil((-expectedItems * Math.log(falsePositiveRate)) / Math.LN2 ** 2);
    if (bits >= 2 ** 31) {
      throw new RangeError(`too many bits for one filter: ${bits}`);
    }
    return new BloomFilter(bits, Math.max(1, Math.round((bits / expectedItems) * Math.LN2)));
  }

  add(item: string): void {
    for (const p of this.positions(item)) {
      this.bits[p >> 3]! |= 1 << (p & 7);
    }
    this.added++;
  }

  /** false: never added. true: probably added. */
  mightContain(item: string): boolean {
    return this.positions(item).every((p) => (this.bits[p >> 3]! & (1 << (p & 7))) !== 0);
  }

  bitCount(): number {
    return this.size;
  }

  hashCount(): number {
    return this.hashes;
  }

  bitsSet(): number {
    let ones = 0;
    for (let byte of this.bits) {
      for (; byte > 0; byte &= byte - 1) {
        ones++;
      }
    }
    return ones;
  }

  itemsAdded(): number {
    return this.added;
  }

  /** (1 - e^(-k n / m))^k for the items added so far. */
  expectedFalsePositiveRate(): number {
    return (1 - Math.exp((-this.hashes * this.added) / this.size)) ** this.hashes;
  }

  private positions(item: string): number[] {
    const [h1, h2] = hash128(item);
    const size = BigInt(this.size);
    return Array.from({ length: this.hashes }, (_, i) => Number((h1 + BigInt(i) * h2) % size));
  }
}

/** A Bloom filter: no false negatives, a tunable rate of false positives. */
export class BloomFilter {
  constructor(bits: number, hashes: number) {
    throw new Error("todo filter");
  }

  /** A filter sized for this many items at this false-positive rate. */
  static forCapacity(expectedItems: number, falsePositiveRate: number): BloomFilter {
    throw new Error("todo size for a capacity");
  }

  add(item: string): void {
    throw new Error("todo add");
  }

  /** false: never added. true: probably added. */
  mightContain(item: string): boolean {
    throw new Error("todo might contain");
  }

  bitCount(): number {
    throw new Error("todo bit count");
  }

  hashCount(): number {
    throw new Error("todo hash count");
  }

  bitsSet(): number {
    throw new Error("todo bits set");
  }

  itemsAdded(): number {
    throw new Error("todo items added");
  }

  /** (1 - e^(-k n / m))^k for the items added so far. */
  expectedFalsePositiveRate(): number {
    throw new Error("todo expected rate");
  }
}

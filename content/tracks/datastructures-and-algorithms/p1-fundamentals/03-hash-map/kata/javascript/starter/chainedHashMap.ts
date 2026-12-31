import type { KeyType } from "./keyType.ts";

/** A hash map with separate chaining, power-of-two buckets and a load factor of 0.75. */
export class ChainedHashMap<K, V> {
  constructor(keyType: KeyType<K>) {
    throw new Error("todo chained hash map");
  }

  get size(): number {
    throw new Error("todo size");
  }

  get bucketCount(): number {
    throw new Error("todo bucket count");
  }

  has(key: K): boolean {
    throw new Error("todo has");
  }

  get(key: K): V | undefined {
    throw new Error("todo get");
  }

  /** Adds or replaces, and returns the previous value. */
  set(key: K, value: V): V | undefined {
    throw new Error("todo set");
  }

  /** Removes the key and returns the value it had. */
  delete(key: K): V | undefined {
    throw new Error("todo delete");
  }

  /** The number of entries in the longest bucket. */
  longestChain(): number {
    throw new Error("todo longest chain");
  }

  /** All keys, in any order. */
  keys(): K[] {
    throw new Error("todo keys");
  }
}

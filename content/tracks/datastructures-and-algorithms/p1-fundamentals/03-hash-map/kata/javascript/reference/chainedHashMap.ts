import type { KeyType } from "./keyType.ts";

const INITIAL_BUCKETS = 16;

interface Entry<K, V> {
  readonly key: K;
  value: V;
  next: Entry<K, V> | undefined;
}

/** A hash map with separate chaining, power-of-two buckets and a load factor of 0.75. */
export class ChainedHashMap<K, V> {
  private readonly keyType: KeyType<K>;
  private buckets = emptyBuckets<K, V>(INITIAL_BUCKETS);
  private entries = 0;

  constructor(keyType: KeyType<K>) {
    this.keyType = keyType;
  }

  get size(): number {
    return this.entries;
  }

  get bucketCount(): number {
    return this.buckets.length;
  }

  has(key: K): boolean {
    return this.find(key) !== undefined;
  }

  get(key: K): V | undefined {
    return this.find(key)?.value;
  }

  /** Adds or replaces, and returns the previous value. */
  set(key: K, value: V): V | undefined {
    const entry = this.find(key);
    if (entry) {
      const old = entry.value;
      entry.value = value;
      return old;
    }
    const index = this.indexOf(key);
    this.buckets[index] = { key, value, next: this.buckets[index] };
    this.entries++;
    if (this.entries > this.buckets.length * 0.75) {
      this.grow();
    }
    return undefined;
  }

  /** Removes the key and returns the value it had. */
  delete(key: K): V | undefined {
    const index = this.indexOf(key);
    let previous: Entry<K, V> | undefined;
    for (let entry = this.buckets[index]; entry; previous = entry, entry = entry.next) {
      if (this.keyType.equals(entry.key, key)) {
        if (previous) {
          previous.next = entry.next;
        } else {
          this.buckets[index] = entry.next;
        }
        this.entries--;
        return entry.value;
      }
    }
    return undefined;
  }

  /** The number of entries in the longest bucket. */
  longestChain(): number {
    let longest = 0;
    for (const head of this.buckets) {
      let length = 0;
      for (let entry = head; entry; entry = entry.next) {
        length++;
      }
      longest = Math.max(longest, length);
    }
    return longest;
  }

  /** All keys, in any order. */
  keys(): K[] {
    const keys: K[] = [];
    for (const head of this.buckets) {
      for (let entry = head; entry; entry = entry.next) {
        keys.push(entry.key);
      }
    }
    return keys;
  }

  private indexOf(key: K): number {
    const h = this.keyType.hash(key);
    return (h ^ (h >>> 16)) & (this.buckets.length - 1);
  }

  private find(key: K): Entry<K, V> | undefined {
    let entry = this.buckets[this.indexOf(key)];
    while (entry && !this.keyType.equals(entry.key, key)) {
      entry = entry.next;
    }
    return entry;
  }

  private grow(): void {
    const old = this.buckets;
    this.buckets = emptyBuckets(old.length * 2);
    for (const head of old) {
      let entry = head;
      while (entry) {
        const next = entry.next;
        const index = this.indexOf(entry.key);
        entry.next = this.buckets[index];
        this.buckets[index] = entry;
        entry = next;
      }
    }
  }
}

function emptyBuckets<K, V>(count: number): (Entry<K, V> | undefined)[] {
  return new Array<Entry<K, V> | undefined>(count).fill(undefined);
}

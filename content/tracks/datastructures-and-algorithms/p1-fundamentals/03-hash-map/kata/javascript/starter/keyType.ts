/** How a hash map treats its keys. Equal keys must have the same hash. */
export interface KeyType<K> {
  /** An unsigned 32-bit number. */
  hash(key: K): number;
  equals(a: K, b: K): boolean;
}

export const stringKeys: KeyType<string> = {
  hash(key) {
    let h = 0;
    for (let i = 0; i < key.length; i++) {
      h = (Math.imul(h, 31) + key.charCodeAt(i)) | 0;
    }
    return h >>> 0;
  },
  equals: (a, b) => a === b,
};

export const numberKeys: KeyType<number> = {
  hash: (key) => key >>> 0,
  equals: (a, b) => a === b,
};

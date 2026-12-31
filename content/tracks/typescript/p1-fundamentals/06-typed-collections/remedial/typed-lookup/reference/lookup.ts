// Small lookups over objects and lists.

/** The value of one property. */
export function prop<T, K extends keyof T>(item: T, key: K): T[K] {
  return item[key];
}

/** The items without null and undefined. */
export function compact<T>(items: readonly (T | null | undefined)[]): T[] {
  return items.filter((item): item is T => item !== null && item !== undefined);
}

/** Each key with its items. */
export function groupBy<T, K>(items: readonly T[], keyOf: (item: T) => K): Map<K, T[]> {
  const groups = new Map<K, T[]>();
  for (const item of items) {
    const key = keyOf(item);
    const group = groups.get(key);
    if (group) {
      group.push(item);
    } else {
      groups.set(key, [item]);
    }
  }
  return groups;
}

/** The first item that passes the test. */
export function findFirst<T, S extends T>(
  items: readonly T[],
  test: (item: T) => item is S,
): S | undefined;
export function findFirst<T>(items: readonly T[], test: (item: T) => boolean): T | undefined;
export function findFirst<T>(items: readonly T[], test: (item: T) => boolean): T | undefined {
  for (const item of items) {
    if (test(item)) {
      return item;
    }
  }
  return undefined;
}

// Small lookups over objects and lists. The signatures are too loose: make them generic.

/** The value of one property. */
export function prop(item: unknown, key: string): unknown {
  throw new Error("todo: write prop()");
}

/** The items without null and undefined. */
export function compact(items: readonly unknown[]): unknown[] {
  throw new Error("todo: write compact()");
}

/** Each key with its items. */
export function groupBy(
  items: readonly any[],
  keyOf: (item: any) => unknown,
): Map<unknown, unknown[]> {
  throw new Error("todo: write groupBy()");
}

/** The first item that passes the test. */
export function findFirst(items: readonly any[], test: (item: any) => boolean): unknown {
  throw new Error("todo: write findFirst()");
}

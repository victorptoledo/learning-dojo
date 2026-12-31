// Lazy helpers for playlists of any length.

/** The items again and again. */
export function loop<T>(items: readonly T[], times = Number.POSITIVE_INFINITY): Generator<T> {
  if (!(times >= 0)) {
    throw new RangeError(`times must be 0 or more, got ${times}`);
  }
  return repeat(items, times);
}

function* repeat<T>(items: readonly T[], times: number): Generator<T> {
  // Without the length check an empty list would spin here forever.
  for (let round = 0; round < times && items.length > 0; round++) {
    yield* items;
  }
}

/** Each item with its number. */
export function* numbered<T>(source: Iterable<T>, start = 1): Generator<[number, T]> {
  let number = start;
  for (const item of source) {
    yield [number++, item];
  }
}

/** The items before the first one that fails. */
export function takeWhile<T, S extends T>(
  source: Iterable<T>,
  test: (item: T) => item is S,
): Generator<S>;
export function takeWhile<T>(source: Iterable<T>, test: (item: T) => boolean): Generator<T>;
export function* takeWhile<T>(source: Iterable<T>, test: (item: T) => boolean): Generator<T> {
  for (const item of source) {
    if (!test(item)) {
      return;
    }
    yield item;
  }
}

/** Each different item once. */
export function* unique<T>(source: Iterable<T>): Generator<T> {
  const seen = new Set<T>();
  for (const item of source) {
    if (!seen.has(item)) {
      seen.add(item);
      yield item;
    }
  }
}

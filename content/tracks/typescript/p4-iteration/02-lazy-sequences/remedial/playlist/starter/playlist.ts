// Lazy helpers for playlists of any length.

/** The items again and again. */
export function loop<T>(items: readonly T[], times = Number.POSITIVE_INFINITY): Generator<T> {
  throw new Error("todo: write loop()");
}

/** Each item with its number. */
export function numbered<T>(source: Iterable<T>, start = 1): Generator<[number, T]> {
  throw new Error("todo: write numbered()");
}

/** The items before the first one that fails. todo: add the type-guard overload. */
export function takeWhile<T>(source: Iterable<T>, test: (item: T) => boolean): Generator<T> {
  throw new Error("todo: write takeWhile()");
}

/** Each different item once. */
export function unique<T>(source: Iterable<T>): Generator<T> {
  throw new Error("todo: write unique()");
}

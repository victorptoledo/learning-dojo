// From the bytes of a buoy to batches of tides, one step at a time.

export type Tide = { place: string; metres: number };
export type Source<T> = AsyncIterable<T> | Iterable<T>;

/** The texts between the ";". */
export async function* records(chunks: Source<Uint8Array>): AsyncGenerator<string> {
  throw new Error("todo: write records()");
}

/** The records that hold a tide. */
export async function* tides(texts: Source<string>): AsyncGenerator<Tide> {
  throw new Error("todo: write tides()");
}

/** Groups of `size` items. */
export async function* batches<T>(source: Source<T>, size: number): AsyncGenerator<T[]> {
  throw new Error("todo: write batches()");
}

/** The first tide higher than `metres`. */
export async function firstAbove(
  source: Source<Tide>,
  metres: number,
): Promise<Tide | undefined> {
  throw new Error("todo: write firstAbove()");
}

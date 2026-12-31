// From the bytes of a buoy to batches of tides, one step at a time.

export type Tide = { place: string; metres: number };
export type Source<T> = AsyncIterable<T> | Iterable<T>;

/** The texts between the ";". */
export async function* records(chunks: Source<Uint8Array>): AsyncGenerator<string> {
  const decoder = new TextDecoder();
  let rest = "";
  for await (const chunk of chunks) {
    // stream: true keeps the bytes of an unfinished character for the next chunk.
    rest += decoder.decode(chunk, { stream: true });
    const parts = rest.split(";");
    rest = parts.pop() ?? "";
    yield* parts.filter((part) => part !== "");
  }
  rest += decoder.decode();
  if (rest !== "") {
    yield rest;
  }
}

/** The records that hold a tide. */
export async function* tides(texts: Source<string>): AsyncGenerator<Tide> {
  for await (const text of texts) {
    const [place = "", value = "", ...extra] = text.split("=");
    const metres = value.trim() === "" ? Number.NaN : Number(value);
    if (place !== "" && extra.length === 0 && Number.isFinite(metres)) {
      yield { place, metres };
    }
  }
}

/** Groups of `size` items. */
export async function* batches<T>(source: Source<T>, size: number): AsyncGenerator<T[]> {
  if (!Number.isInteger(size) || size < 1) {
    throw new RangeError(`size must be a positive integer, got ${size}`);
  }
  let batch: T[] = [];
  for await (const item of source) {
    batch.push(item);
    if (batch.length === size) {
      yield batch;
      batch = [];
    }
  }
  if (batch.length > 0) {
    yield batch;
  }
}

/** The first tide higher than `metres`. */
export async function firstAbove(
  source: Source<Tide>,
  metres: number,
): Promise<Tide | undefined> {
  for await (const tide of source) {
    if (tide.metres > metres) {
      return tide;
    }
  }
  return undefined;
}

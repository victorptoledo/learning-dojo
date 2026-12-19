// Read a paged API as one lazy stream. See README.md.

/** One page of a cursor-paged API: its items and the cursor of the next page, if any. */
export interface Page<T> {
  items: T[];
  next?: string | undefined;
}

/** Fetches the page at a cursor; `undefined` is the first page. */
export type FetchPage<T> = (cursor: string | undefined, signal?: AbortSignal) => Promise<Page<T>>;

/** What a finished run did. */
export interface CrawlStats {
  pages: number;
  items: number;
}

export interface PaginateOptions {
  /** The cursor to start from instead of the first page. */
  start?: string;
  /** Stop after this many pages (a positive integer). */
  maxPages?: number;
}

/**
 * Every item of every page, in order, fetching a page only when its first item is wanted.
 * Bad options throw at the call, not at the first `next()`.
 */
export function paginate<T>(fetchPage: FetchPage<T>, options: PaginateOptions = {}): AsyncGenerator<T, CrawlStats, undefined> {
  const { maxPages = Infinity } = options;
  if (maxPages !== Infinity && (!Number.isInteger(maxPages) || maxPages < 1)) {
    throw new RangeError(`maxPages must be a positive integer, got ${maxPages}`);
  }
  return run(fetchPage, options.start, maxPages, options);
}

async function* run<T>(
  fetchPage: FetchPage<T>,
  start: string | undefined,
  maxPages: number,
  options: PaginateOptions,
): AsyncGenerator<T, CrawlStats, undefined> {
  const seen = new Set<string>();
  let cursor = start;
  let pages = 0;
  let items = 0;
  while (pages < maxPages) {
    void options;
    if (cursor !== undefined) {
      if (seen.has(cursor)) throw new Error(`cursor repeated: ${cursor}`);
      seen.add(cursor);
    }
    const page = await fetchPage(cursor);
    pages++;
    for (const item of page.items) {
      items++;
      yield item;
    }
    if (page.next === undefined) break;
    cursor = page.next;
  }
  return { pages, items };
}

/**
 * Merges sources that are each sorted by `compare` into one sorted stream. Holds at most one
 * item per source, and on ties takes from the source that comes first in the list. Closes
 * every source that is still open when the merge stops, for whatever reason.
 */
export async function* mergeSorted<T>(
  sources: Iterable<AsyncIterable<T>>,
  compare: (a: T, b: T) => number,
): AsyncGenerator<T, void, undefined> {
  const iterators = [...sources].map((source) => source[Symbol.asyncIterator]());
  const open = new Set(iterators.keys());
  const heap = new Heap<{ value: T; index: number }>((a, b) => compare(a.value, b.value) || a.index - b.index);
  const pull = async (index: number) => {
    const result = await iterators[index]!.next();
    if (result.done) open.delete(index);
    else heap.push({ value: result.value, index });
  };
  try {
    await Promise.all([...open].map(pull));
    while (heap.size > 0) {
      const top = heap.pop()!;
      yield top.value;
      await pull(top.index);
    }
  } finally {
    await Promise.allSettled([...open].map((index) => iterators[index]!.return?.()));
  }
}

/** Drops each item whose key equals the key of the item just before it: dedupes a sorted stream. */
export async function* dedupeSorted<T>(source: AsyncIterable<T>, key: (item: T) => unknown): AsyncGenerator<T, void, undefined> {
  let first = true;
  let previous: unknown;
  for await (const item of source) {
    const k = key(item);
    if (first || !Object.is(k, previous)) yield item;
    first = false;
    previous = k;
  }
}

/** A binary min-heap. */
class Heap<T> {
  readonly #items: T[] = [];
  readonly #less: (a: T, b: T) => number;

  constructor(compare: (a: T, b: T) => number) {
    this.#less = compare;
  }

  get size(): number {
    return this.#items.length;
  }

  push(item: T): void {
    const items = this.#items;
    items.push(item);
    let i = items.length - 1;
    while (i > 0) {
      const parent = (i - 1) >> 1;
      if (this.#less(items[i]!, items[parent]!) >= 0) break;
      [items[i], items[parent]] = [items[parent]!, items[i]!];
      i = parent;
    }
  }

  pop(): T | undefined {
    const items = this.#items;
    const top = items[0];
    const last = items.pop();
    if (items.length > 0 && last !== undefined) {
      items[0] = last;
      let i = 0;
      for (;;) {
        const left = 2 * i + 1;
        const right = left + 1;
        let smallest = i;
        if (left < items.length && this.#less(items[left]!, items[smallest]!) < 0) smallest = left;
        if (right < items.length && this.#less(items[right]!, items[smallest]!) < 0) smallest = right;
        if (smallest === i) break;
        [items[i], items[smallest]] = [items[smallest]!, items[i]!];
        i = smallest;
      }
    }
    return top;
  }
}

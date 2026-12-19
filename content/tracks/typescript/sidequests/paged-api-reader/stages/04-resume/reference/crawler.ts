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
  /** Cancels the run: passed to every fetch, and checked before each one. */
  signal?: AbortSignal;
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
    options.signal?.throwIfAborted();
    if (cursor !== undefined) {
      if (seen.has(cursor)) throw new Error(`cursor repeated: ${cursor}`);
      seen.add(cursor);
    }
    const page = await fetchPage(cursor, options.signal);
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

/** Time, so tests can control it. */
export interface Clock {
  now(): number;
  /** Resolves after `ms`; rejects with `signal.reason` when the signal aborts first. */
  sleep(ms: number, signal?: AbortSignal): Promise<void>;
}

/** An HTTP failure. `retryAfterMs` comes from a Retry-After header. */
export class HttpError extends Error {
  override readonly name = "HttpError";
  readonly status: number;
  readonly retryAfterMs: number | undefined;

  constructor(status: number, retryAfterMs?: number) {
    super(`HTTP ${status}`);
    this.status = status;
    this.retryAfterMs = retryAfterMs;
  }
}

export interface RetryOptions {
  /** How many tries in all (a positive integer). */
  attempts: number;
  /** The wait after the first failure; it doubles after each one. */
  baseMs: number;
  clock: Clock;
  retryable?: (error: unknown) => boolean;
}

const isTransient = (error: unknown): boolean =>
  error instanceof HttpError && (error.status === 429 || error.status >= 500);

/** Retries a failing fetch with exponential backoff, or the server's Retry-After when it sent one. */
export function withRetry<T>(fetchPage: FetchPage<T>, options: RetryOptions): FetchPage<T> {
  const { attempts, baseMs, clock, retryable = isTransient } = options;
  if (!Number.isInteger(attempts) || attempts < 1) throw new RangeError(`attempts must be a positive integer, got ${attempts}`);
  return async (cursor, signal) => {
    for (let attempt = 1; ; attempt++) {
      try {
        return await fetchPage(cursor, signal);
      } catch (error) {
        if (attempt >= attempts || !retryable(error)) throw error;
        const wait = error instanceof HttpError && error.retryAfterMs !== undefined ? error.retryAfterMs : baseMs * 2 ** (attempt - 1);
        await clock.sleep(wait, signal);
      }
    }
  };
}

export interface RateOptions {
  /** Calls allowed per second on average (positive). */
  perSecond: number;
  /** Calls allowed at once after a quiet time (a positive integer, 1 by default). */
  burst?: number;
  clock: Clock;
}

/** A token bucket in front of a fetch: waits for a token before each call. */
export function rateLimited<T>(fetchPage: FetchPage<T>, options: RateOptions): FetchPage<T> {
  const { perSecond, burst = 1, clock } = options;
  if (!(perSecond > 0) || !Number.isFinite(perSecond)) throw new RangeError(`perSecond must be positive, got ${perSecond}`);
  if (!Number.isInteger(burst) || burst < 1) throw new RangeError(`burst must be a positive integer, got ${burst}`);
  let tokens = burst;
  let updated = clock.now();
  let queue: Promise<unknown> = Promise.resolve();
  const take = async (signal?: AbortSignal) => {
    for (;;) {
      const now = clock.now();
      tokens = Math.min(burst, tokens + ((now - updated) * perSecond) / 1000);
      updated = now;
      if (tokens >= 1) {
        tokens -= 1;
        return;
      }
      await clock.sleep(Math.ceil(((1 - tokens) * 1000) / perSecond), signal);
    }
  };
  return (cursor, signal) => {
    const turn = queue.then(() => take(signal));
    queue = turn.catch(() => undefined);
    return turn.then(() => fetchPage(cursor, signal));
  };
}

/** Where to resume: the page to fetch again and how many of its items were already handled. */
export interface Checkpoint {
  cursor: string | undefined;
  done: number;
  finished: boolean;
}

/** An item and the checkpoint to resume from after it. */
export interface Resumable<T> {
  item: T;
  checkpoint: Checkpoint;
}

/**
 * Like `paginate`, but each item comes with a checkpoint that can be saved as JSON. A run
 * started from that checkpoint yields exactly the items after it. The stats count only the
 * pages fetched and the items yielded by this run.
 */
export async function* resumable<T>(
  fetchPage: FetchPage<T>,
  from?: Checkpoint,
  signal?: AbortSignal,
): AsyncGenerator<Resumable<T>, CrawlStats, undefined> {
  if (from?.finished) return { pages: 0, items: 0 };
  if (from !== undefined && (!Number.isInteger(from.done) || from.done < 0)) {
    throw new RangeError(`checkpoint.done must be a non-negative integer, got ${from.done}`);
  }
  let cursor = from?.cursor;
  let skip = from?.done ?? 0;
  let pages = 0;
  let items = 0;
  for (;;) {
    signal?.throwIfAborted();
    const page = await fetchPage(cursor, signal);
    pages++;
    if (skip > page.items.length) throw new Error(`checkpoint skips ${skip} items but the page has ${page.items.length}`);
    for (let i = skip; i < page.items.length; i++) {
      const last = i === page.items.length - 1;
      const checkpoint: Checkpoint = last
        ? { cursor: page.next, done: 0, finished: page.next === undefined }
        : { cursor, done: i + 1, finished: false };
      items++;
      yield { item: page.items[i]!, checkpoint };
    }
    skip = 0;
    if (page.next === undefined) break;
    cursor = page.next;
  }
  return { pages, items };
}

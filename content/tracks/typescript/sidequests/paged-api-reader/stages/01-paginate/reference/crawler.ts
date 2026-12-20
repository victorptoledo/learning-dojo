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

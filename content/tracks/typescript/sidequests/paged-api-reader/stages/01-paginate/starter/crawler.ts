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
  throw new Error(`todo: paginate(${fetchPage.name}, ${JSON.stringify(options)})`);
}

// A fake paged API for the tests: it records every fetch and can fail on purpose.
import type { FetchPage, Page } from "../crawler.ts";

export interface FakeApi<T> {
  fetch: FetchPage<T>;
  /** The cursors fetched, in order ("first" for undefined). */
  calls: string[];
}

/** Pages keyed by cursor; the first page has the key "first". */
export function fakeApi<T>(pages: Record<string, Page<T>>): FakeApi<T> {
  const calls: string[] = [];
  const fetch: FetchPage<T> = async (cursor) => {
    const key = cursor ?? "first";
    calls.push(key);
    const page = pages[key];
    if (page === undefined) throw new Error(`no page ${key}`);
    return { items: [...page.items], next: page.next };
  };
  return { fetch, calls };
}

/** Numbered pages: pagesOf([1, 2], [3]) is first -> "p2" -> end. */
export function pagesOf<T>(...pages: T[][]): Record<string, Page<T>> {
  const out: Record<string, Page<T>> = {};
  pages.forEach((items, i) => {
    out[i === 0 ? "first" : `p${i + 1}`] = { items, next: i + 1 < pages.length ? `p${i + 2}` : undefined };
  });
  return out;
}

/** Every item of an async iterable, and what its generator returned. */
export async function drain<T, R>(source: AsyncIterator<T, R>): Promise<{ items: T[]; result: R }> {
  const items: T[] = [];
  for (;;) {
    const step = await source.next();
    if (step.done) return { items, result: step.value };
    items.push(step.value);
  }
}

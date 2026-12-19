import { resumable, type CrawlStats, type FetchPage, type Resumable } from "../crawler.ts";
import type { Equal, Expect } from "./expect.ts";

declare const orders: FetchPage<{ id: string }>;

const run = resumable(orders);
export type Run = Expect<Equal<typeof run, AsyncGenerator<Resumable<{ id: string }>, CrawlStats, undefined>>>;

// @ts-expect-error a checkpoint says whether the run finished
export const partial = resumable(orders, { cursor: "x", done: 0 });

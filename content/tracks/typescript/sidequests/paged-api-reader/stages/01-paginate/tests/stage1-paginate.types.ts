import { paginate, type CrawlStats, type FetchPage } from "../crawler.ts";
import type { Equal, Expect } from "./expect.ts";

declare const users: FetchPage<{ id: number; name: string }>;

const run = paginate(users);
export type Paginate = Expect<Equal<typeof run, AsyncGenerator<{ id: number; name: string }, CrawlStats, undefined>>>;

// @ts-expect-error a page must have items
export const noItems: FetchPage<number> = async () => ({ next: "x" });

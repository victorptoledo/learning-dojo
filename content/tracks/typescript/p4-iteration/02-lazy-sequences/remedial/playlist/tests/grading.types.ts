import { numbered, takeWhile } from "../playlist.ts";
import type { Equal, Expect } from "./expect.ts";

// test: numbered gives tuples
const pairs = [...numbered(["a"])];
export type Pairs = Expect<Equal<typeof pairs, [number, string][]>>;

// test: takeWhile with a type guard narrows the items
const mixed: (string | number)[] = [];
const words = [...takeWhile(mixed, (item): item is string => typeof item === "string")];
export type Words = Expect<Equal<typeof words, string[]>>;

// test: takeWhile with a plain test keeps the type
const short = [...takeWhile(["a"], (item) => item.length < 3)];
export type Short = Expect<Equal<typeof short, string[]>>;

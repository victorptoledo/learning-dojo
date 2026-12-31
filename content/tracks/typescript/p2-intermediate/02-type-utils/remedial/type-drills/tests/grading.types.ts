import type {
  DeepPartial,
  FirstArg,
  MethodNames,
  Nullable,
  Prefixed,
  TrimStart,
} from "../drills.ts";
import type { Equal, Expect } from "./expect.ts";

// test: Nullable keeps optional and readonly
export type NullableModifiers = Expect<
  Equal<Nullable<{ a?: string; readonly b: number }>, { a?: string | null; readonly b: number | null }>
>;

// test: Prefixed renames every key
export type PrefixedRow = Expect<
  Equal<Prefixed<{ id: number; name: string }, "user_">, { user_id: number; user_name: string }>
>;

// test: Prefixed drops the keys that are not strings
export type PrefixedStrings = Expect<Equal<Prefixed<{ a: 1; 0: 2 }, "x_">, { x_a: 1 }>>;

// test: MethodNames finds the methods
type Job = { id: number; run(): void; stop: (force: boolean) => string };
export type JobMethods = Expect<Equal<MethodNames<Job>, "run" | "stop">>;

// test: MethodNames without methods is never
export type NoMethods = Expect<Equal<MethodNames<{ id: number }>, never>>;

// test: FirstArg reads the first parameter
export type FirstOfTwo = Expect<Equal<FirstArg<(id: number, name: string) => void>, number>>;

// test: FirstArg of anything else is never
export type NoParameters = Expect<Equal<FirstArg<() => void>, never>>;
export type NotAFunction = Expect<Equal<FirstArg<string>, never>>;

// test: DeepPartial reaches nested objects
export type PartialConfig = Expect<
  Equal<
    DeepPartial<{ server: { port: number; tls: { cert: string } }; name: string }>,
    { server?: { port?: number; tls?: { cert?: string } }; name?: string }
  >
>;

// test: DeepPartial leaves arrays and functions as they are
export type PartialLists = Expect<
  Equal<
    DeepPartial<{ tags: { id: number }[]; done: () => void }>,
    { tags?: { id: number }[]; done?: () => void }
  >
>;

// test: TrimStart removes only the leading spaces
export type Trimmed = Expect<Equal<TrimStart<"   hi there ">, "hi there ">>;
export type NothingToTrim = Expect<Equal<TrimStart<"hi">, "hi">>;
export type OnlySpaces = Expect<Equal<TrimStart<"  ">, "">>;

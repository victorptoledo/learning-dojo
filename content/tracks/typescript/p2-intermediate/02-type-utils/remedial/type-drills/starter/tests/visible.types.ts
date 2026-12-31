import type { Nullable } from "../drills.ts";
import type { Equal, Expect } from "./expect.ts";

// test: Nullable adds null to every property
export type NullableUser = Expect<
  Equal<Nullable<{ name: string; age: number }>, { name: string | null; age: number | null }>
>;

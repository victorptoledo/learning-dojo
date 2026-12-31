import { prop } from "../lookup.ts";
import type { Equal, Expect } from "./expect.ts";

// test: prop knows the type of the property
const age = prop({ name: "Ada", age: 36 }, "age");
export type Age = Expect<Equal<typeof age, number>>;

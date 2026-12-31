import { HOURS, isPriority, type Priority } from "../priority.ts";
import type { Equal, Expect } from "./expect.ts";

// test: Priority is the union of the list
export type PriorityUnion = Expect<Equal<Priority, "low" | "normal" | "urgent">>;

// test: HOURS keeps its keys and literal values
export type HoursKeys = Expect<Equal<keyof typeof HOURS, Priority>>;
export type UrgentHours = Expect<Equal<(typeof HOURS)["urgent"], 2>>;

// test: isPriority narrows unknown
const value: unknown = "low";
if (isPriority(value)) {
  const priority: "low" | "normal" | "urgent" = value;
  console.assert(priority);
}

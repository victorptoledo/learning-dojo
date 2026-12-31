import type { CommandOf, CommandType } from "../commands.ts";
import type { Handlers } from "../robot.ts";
import type { checksum, split } from "../vendor/checksum.js";
import type { Equal, Expect } from "./expect.ts";

// test: checksum is typed
export type ChecksumType = Expect<Equal<typeof checksum, (text: string) => number>>;

// test: split may return null
export type SplitArgument = Expect<Equal<Parameters<typeof split>, [message: string]>>;
export type SplitResult = Expect<
  Equal<ReturnType<typeof split>, { text: string; sum: number } | null>
>;

// test: the command types come from the schema
export type Types = Expect<Equal<CommandType, "move" | "turn" | "say">>;
export type Turn = Expect<
  Equal<CommandOf<"turn">, { type: "turn"; direction: "left" | "right" }>
>;

// test: each handler gets its own command
export type MoveHandler = Expect<
  Equal<Parameters<Handlers["move"]>[0], { type: "move"; metres: number }>
>;

// test: a handler cannot be left out
// @ts-expect-error: "say" is missing
export const incomplete: Handlers = { move: () => "", turn: () => "" };

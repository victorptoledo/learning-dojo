import type { Signup, SignupInput, TicketCode } from "../signup.ts";
import type { Equal, Expect } from "./expect.ts";

// test: the output always has seats
export type Seats = Expect<Equal<Signup["seats"], number>>;

// test: the input may leave seats out
export const input: SignupInput = { name: "Ada", email: "ada@dojo.dev" };

// test: diet is a union of three words or undefined
export type Diet = Expect<Equal<Signup["diet"], "none" | "vegetarian" | "vegan" | undefined>>;

// test: a plain string is not a TicketCode
// @ts-expect-error: only the schema makes one
export const code: TicketCode = "T-123456";

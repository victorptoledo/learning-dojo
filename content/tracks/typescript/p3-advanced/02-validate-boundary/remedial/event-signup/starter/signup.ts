// Signups for an event, checked where they enter the program.

import { z } from "zod";

/** todo: the four fields of the form. */
export const SignupSchema = z.object({});

export type Signup = z.infer<typeof SignupSchema>;
export type SignupInput = z.input<typeof SignupSchema>;

export type Parsed = { ok: true; signup: Signup } | { ok: false; problems: string[] };

/** The signup in a JSON body, or everything that is wrong with it. */
export function parseSignup(body: string): Parsed {
  throw new Error("todo: write parseSignup()");
}

/** todo: T- and six digits, branded "TicketCode". */
export const TicketCodeSchema = z.string();

export type TicketCode = z.infer<typeof TicketCodeSchema>;

/** The branded code, or null. */
export function parseCode(text: string): TicketCode | null {
  throw new Error("todo: write parseCode()");
}

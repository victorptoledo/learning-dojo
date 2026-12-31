// Signups for an event, checked where they enter the program.

import { z } from "zod";

export const SignupSchema = z.object({
  name: z.string().trim().min(1),
  email: z.email(),
  seats: z.int().min(1).max(4).default(1),
  diet: z.enum(["none", "vegetarian", "vegan"]).optional(),
});

export type Signup = z.infer<typeof SignupSchema>;
export type SignupInput = z.input<typeof SignupSchema>;

export type Parsed = { ok: true; signup: Signup } | { ok: false; problems: string[] };

/** The signup in a JSON body, or everything that is wrong with it. */
export function parseSignup(body: string): Parsed {
  let input: unknown;
  try {
    input = JSON.parse(body);
  } catch {
    return { ok: false, problems: ["body: not JSON"] };
  }
  const result = SignupSchema.safeParse(input);
  if (result.success) {
    return { ok: true, signup: result.data };
  }
  const problems = result.error.issues.map(
    (issue) => `${issue.path.join(".") || "body"}: ${issue.message}`,
  );
  return { ok: false, problems };
}

export const TicketCodeSchema = z
  .string()
  .regex(/^T-[0-9]{6}$/)
  .brand<"TicketCode">();

export type TicketCode = z.infer<typeof TicketCodeSchema>;

/** The branded code, or null. */
export function parseCode(text: string): TicketCode | null {
  const result = TicketCodeSchema.safeParse(text);
  return result.success ? result.data : null;
}

import type { Finding } from "./finding.ts";

/**
 * Checks an OpenAPI document against the company's API style guide (see README.md): every finding,
 * sorted by pointer, then rule, then message.
 */
export function lint(text: string): Finding[] {
  throw new Error("todo ");
}

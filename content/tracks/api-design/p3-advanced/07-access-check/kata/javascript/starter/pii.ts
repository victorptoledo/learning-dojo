export type PiiKind = "EMAIL" | "PHONE" | "NAME" | "SECRET";

/** Masks personal data for callers without the `pii:read` scope; never changes its input. */
export function redact(
  record: Readonly<Record<string, unknown>>,
  classification: Readonly<Record<string, PiiKind>>,
  scopes: readonly string[],
): Record<string, unknown> {
  throw new Error("todo ");
}

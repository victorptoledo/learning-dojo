export type PiiKind = "EMAIL" | "PHONE" | "NAME" | "SECRET";

/** Masks personal data for callers without the `pii:read` scope; never changes its input. */
export function redact(
  record: Readonly<Record<string, unknown>>,
  classification: Readonly<Record<string, PiiKind>>,
  scopes: readonly string[],
): Record<string, unknown> {
  if (scopes.includes("pii:read")) return { ...record };
  return Object.fromEntries(
    Object.entries(record).flatMap(([field, value]): [string, unknown][] => {
      const kind = classification[field];
      if (kind === undefined || value === null) return [[field, value]];
      return kind === "SECRET" ? [] : [[field, mask(kind, String(value))]];
    }),
  );
}

function mask(kind: Exclude<PiiKind, "SECRET">, value: string): string {
  switch (kind) {
    case "EMAIL": {
      const at = value.indexOf("@");
      return at > 0 ? `${value[0]}***${value.slice(at)}` : "***";
    }
    case "PHONE": {
      const digits = value.replace(/\D/g, "");
      return digits.length >= 4 ? `***${digits.slice(-4)}` : "***";
    }
    case "NAME":
      return value.trim() === "" ? "***" : `${value.trim()[0]}.`;
  }
}

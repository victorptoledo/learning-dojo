export type ClassValue = string | false | null | undefined | Record<string, boolean | null | undefined> | readonly ClassValue[];

/** Joins class names: strings as they are, objects by their truthy keys, arrays flattened, falsy values skipped. */
export function cx(...values: ClassValue[]): string {
  const out: string[] = [];
  for (const value of values) {
    if (!value) {
      continue;
    }
    if (typeof value === "string") {
      out.push(value);
    } else if (Array.isArray(value)) {
      const nested = cx(...(value as readonly ClassValue[]));
      if (nested) {
        out.push(nested);
      }
    } else {
      for (const [name, on] of Object.entries(value)) {
        if (on) {
          out.push(name);
        }
      }
    }
  }
  return out.join(" ");
}

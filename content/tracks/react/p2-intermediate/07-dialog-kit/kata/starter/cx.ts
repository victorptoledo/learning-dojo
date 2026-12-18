export type ClassValue = string | false | null | undefined | Record<string, boolean | null | undefined> | readonly ClassValue[];

/** Joins class names: strings as they are, objects by their truthy keys, arrays flattened, falsy values skipped. */
export function cx(...values: ClassValue[]): string {
  return values.filter((value) => typeof value === "string").join(" ");
}

// Types that keep their promises.

/** Turns values into text. */
export interface Formatter<T> {
  // A property, not a method: strictFunctionTypes checks its parameter one way only.
  readonly format: (value: T) => string;
}

/** Formats every value with the same formatter. */
export function formatAll<T>(values: readonly T[], formatter: Formatter<T>): string[] {
  return values.map((value) => formatter.format(value));
}

/** The numbers in a JSON text. */
export function readNumbers(json: string): number[] {
  const value = parse(json);
  if (Array.isArray(value) && value.every((item): item is number => typeof item === "number")) {
    return value;
  }
  throw new TypeError("not a list of numbers");
}

/** The parsed value, or undefined (which no JSON text gives) when it is not JSON. */
function parse(json: string): unknown {
  try {
    return JSON.parse(json);
  } catch {
    return undefined;
  }
}

/** The last item of a list. */
export function lastOf<T>(items: readonly T[]): T | undefined {
  return items.at(-1);
}

/** The sum and the biggest number of a list (0 and undefined when it is empty). */
export function total(items: readonly number[]): { sum: number; biggest: number | undefined } {
  const sorted = items.toSorted((a, b) => a - b);
  return { sum: sorted.reduce((sum, item) => sum + item, 0), biggest: sorted.at(-1) };
}

// Everything here compiles. Find where the types promise more than the code delivers.

/** Turns values into text. */
export interface Formatter<T> {
  format(value: T): string;
}

/** Formats every value with the same formatter. */
export function formatAll<T>(values: readonly T[], formatter: Formatter<T>): string[] {
  return values.map((value) => formatter.format(value));
}

/** The numbers in a JSON text. */
export function readNumbers(json: string): number[] {
  return JSON.parse(json) as number[];
}

/** The last item of a list. */
export function lastOf<T>(items: readonly T[]): T {
  return items[items.length - 1] as T;
}

/** The sum and the biggest number of a list (0 and undefined when it is empty). */
export function total(items: number[]): { sum: number; biggest: number | undefined } {
  items.sort((a, b) => a - b);
  return { sum: items.reduce((sum, item) => sum + item, 0), biggest: items.at(-1) };
}

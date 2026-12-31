// The public API of the theme kit.

import { z } from "zod";

export type Theme = Record<string, readonly string[]>;

/** Returns the options as they are, with their literal types. */
export function defineTheme<const T extends Theme>(options: T): T {
  for (const [name, choices] of Object.entries(options)) {
    if (choices.length === 0) {
      throw new RangeError(`option ${name} has no choices`);
    }
  }
  return options;
}

/** The union of the choices of one option. */
export type Choice<T extends Theme, K extends keyof T> = T[K][number];

export type Choices<T extends Theme> = { [K in keyof T]?: Choice<T, K> };

/** The choices in untrusted input, or null. */
export function parseChoices<T extends Theme>(theme: T, input: unknown): Choices<T> | null {
  const shape = Object.fromEntries(
    Object.entries(theme).map(([name, choices]) => [name, z.enum([...choices]).optional()]),
  );
  const result = z.strictObject(shape).safeParse(input);
  // The schema is built from the theme, so what it accepts is a Choices<T>.
  return result.success ? (result.data as Choices<T>) : null;
}

export type LoadResult = "applied" | "invalid" | "stale";

export type ThemeClient<T extends Theme> = {
  get<K extends keyof T>(key: K): Choice<T, K>;
  load(fetchChoices: () => Promise<unknown>): Promise<LoadResult>;
};

/** A client that starts with the first choice of every option. */
export function createTheme<T extends Theme>(theme: T): ThemeClient<T> {
  let loaded: Choices<T> = {};
  let latest = 0;
  return {
    get: <K extends keyof T>(key: K) => (loaded[key] ?? theme[key]?.[0]) as Choice<T, K>,
    async load(fetchChoices) {
      const number = ++latest;
      const input = await fetchChoices();
      if (number !== latest) {
        return "stale";
      }
      const choices = parseChoices(theme, input);
      if (choices === null) {
        return "invalid";
      }
      loaded = choices;
      return "applied";
    },
  };
}

// The public API of the theme kit.

export type Theme = Record<string, readonly string[]>;

/** Returns the options as they are, with their literal types. todo: keep the literals. */
export function defineTheme<T extends Theme>(options: T): T {
  throw new Error("todo: write defineTheme()");
}

/** todo: the union of the choices of one option. */
export type Choice<T extends Theme, K extends keyof T> = string;

export type Choices<T extends Theme> = { [K in keyof T]?: Choice<T, K> };

/** The choices in untrusted input, or null. */
export function parseChoices<T extends Theme>(theme: T, input: unknown): Choices<T> | null {
  throw new Error("todo: write parseChoices()");
}

export type LoadResult = "applied" | "invalid" | "stale";

export type ThemeClient<T extends Theme> = {
  get<K extends keyof T>(key: K): Choice<T, K>;
  load(fetchChoices: () => Promise<unknown>): Promise<LoadResult>;
};

/** A client that starts with the first choice of every option. */
export function createTheme<T extends Theme>(theme: T): ThemeClient<T> {
  throw new Error("todo: write createTheme()");
}

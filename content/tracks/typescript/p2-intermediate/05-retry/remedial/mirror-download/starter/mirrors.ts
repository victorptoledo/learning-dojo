// Getting a result from sources that fail or are not ready yet.

export type PollOptions = {
  attempts: number;
  delayMs: number;
  /** How to pause; a real timer by default. */
  wait?: (ms: number) => Promise<void>;
};

/** A readable message for any thrown value. */
export function messageOf(error: unknown): string {
  throw new Error("todo: write messageOf()");
}

/** The result of the first task that succeeds, trying them in order. */
export async function firstOk<T>(tasks: readonly (() => Promise<T>)[]): Promise<T> {
  throw new Error("todo: write firstOk()");
}

/** Calls check until it gives a value. */
export async function poll<T>(
  check: () => Promise<T | undefined>,
  options: PollOptions,
): Promise<T> {
  throw new Error("todo: write poll()");
}

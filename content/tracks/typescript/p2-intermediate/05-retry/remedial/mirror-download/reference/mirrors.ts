// Getting a result from sources that fail or are not ready yet.

export type PollOptions = {
  attempts: number;
  delayMs: number;
  /** How to pause; a real timer by default. */
  wait?: (ms: number) => Promise<void>;
};

const pause = (ms: number) => new Promise<void>((resolve) => setTimeout(resolve, ms));

/** A readable message for any thrown value. */
export function messageOf(error: unknown): string {
  if (error instanceof Error) {
    return error.message;
  }
  return typeof error === "string" ? error : "unknown error";
}

/** The result of the first task that succeeds, trying them in order. */
export async function firstOk<T>(tasks: readonly (() => Promise<T>)[]): Promise<T> {
  const errors: unknown[] = [];
  for (const task of tasks) {
    try {
      return await task();
    } catch (error) {
      errors.push(error);
    }
  }
  throw new AggregateError(errors, `all failed: ${errors.map(messageOf).join("; ")}`);
}

/** Calls check until it gives a value. */
export async function poll<T>(
  check: () => Promise<T | undefined>,
  { attempts, delayMs, wait = pause }: PollOptions,
): Promise<T> {
  for (let attempt = 1; attempt <= attempts; attempt++) {
    const value = await check();
    if (value !== undefined) {
      return value;
    }
    if (attempt < attempts) {
      await wait(delayMs);
    }
  }
  throw new Error(`not ready after ${attempts} attempts`);
}

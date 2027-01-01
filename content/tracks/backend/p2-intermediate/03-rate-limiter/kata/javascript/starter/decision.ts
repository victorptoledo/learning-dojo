/** The answer for one request: allowed or not, what is left, and when to retry (0 when allowed). */
export interface Decision {
  readonly allowed: boolean;
  readonly remaining: number;
  readonly retryAfterMs: number;
}

/** The time in nanoseconds. `process.hrtime.bigint` is one. */
export type Now = () => bigint;

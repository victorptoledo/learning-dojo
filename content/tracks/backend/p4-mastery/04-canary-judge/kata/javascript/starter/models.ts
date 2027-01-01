/** What the three parts read and answer. Written for you. */

export type Decision = "PROMOTE" | "HOLD" | "ROLLBACK";

/** What one side of the comparison saw during the observation window. */
export interface Window {
  readonly requests: number;
  readonly errors: number;
  readonly latenciesMs: readonly number[];
}

export interface Thresholds {
  /** The traffic (at least 1) that each side needs before a decision means anything. */
  readonly minRequests: number;
  /** How much higher the error rate may be, in absolute terms: 0.01 is one point. */
  readonly maxErrorRateIncrease: number;
  /** How much higher the p99 may be, relative to the baseline: 0.2 is 20 %. */
  readonly maxLatencyIncrease: number;
}

export interface Verdict {
  readonly decision: Decision;
  readonly reasons: readonly string[];
}

export type OrderStatus = "OPEN" | "CLOSED" | "CANCELLED";

/** The order as the new checkout models it. */
export interface Order {
  readonly id: string;
  readonly customer: string;
  readonly status: OrderStatus;
  readonly totalCents: number;
}

/** The legacy record could not be translated; the message names the field. */
export class LegacyDataError extends Error {
  override name = "LegacyDataError";
}

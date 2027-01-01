/** The retry policy and the breaker from the Resilient Client kata. Written for you. */
import { TransientError } from "./rateProvider.ts";

/** At most `maxAttempts` attempts; the waits, in ms, grow up to `maxDelay`. */
export class RetryPolicy {
  readonly maxAttempts: number;
  readonly #initialDelay: number;
  readonly #multiplier: number;
  readonly #maxDelay: number;

  constructor(maxAttempts: number, initialDelay: number, multiplier: number, maxDelay: number) {
    this.maxAttempts = maxAttempts;
    this.#initialDelay = initialDelay;
    this.#multiplier = multiplier;
    this.#maxDelay = maxDelay;
  }

  /** The wait before this attempt (2 is the first retry). */
  delayBefore(attempt: number): number {
    return attempt < 2 ? 0 : Math.min(this.#initialDelay * this.#multiplier ** (attempt - 2), this.#maxDelay);
  }
}

/** The circuit is open: the call was not even attempted. */
export class CircuitOpenError extends Error {
  override name = "CircuitOpenError";
}

/**
 * Only a `TransientError` counts as a failure: a wrong request (an unknown currency) says nothing
 * about the health of the service.
 */
export class CircuitBreaker {
  readonly openMs: number;
  readonly #failureThreshold: number;
  readonly #now: () => number;
  #failures = 0;
  #openedAt: number | undefined;
  #trialRunning = false;

  constructor(failureThreshold: number, openMs: number, now: () => number) {
    this.openMs = openMs;
    this.#failureThreshold = failureThreshold;
    this.#now = now;
  }

  /** Runs the action, or rejects with `CircuitOpenError` without running it. */
  async call<T>(action: () => Promise<T>): Promise<T> {
    const wasOpen = this.#openedAt !== undefined;
    if (this.#trialRunning || (this.#openedAt !== undefined && this.#now() < this.#openedAt + this.openMs)) {
      throw new CircuitOpenError("circuit open");
    }
    this.#trialRunning = wasOpen;
    try {
      const result = await action();
      this.#failures = 0;
      this.#openedAt = undefined;
      return result;
    } catch (error) {
      if (error instanceof TransientError) {
        this.#failures++;
        if (wasOpen || this.#failures >= this.#failureThreshold) this.#openedAt = this.#now();
      }
      throw error;
    } finally {
      if (wasOpen) this.#trialRunning = false;
    }
  }
}

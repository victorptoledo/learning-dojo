import { CircuitOpenError } from "./errors.ts";

export type State = "CLOSED" | "OPEN" | "HALF_OPEN";

/** Stops calling a dependency that keeps failing. */
export class CircuitBreaker {
  readonly failureThreshold: number;
  readonly openMs: number;
  /** The time in ms. */
  readonly now: () => number;
  #state: State = "CLOSED";
  #failures = 0;
  #openedAt = 0;
  #trialRunning = false;

  constructor(failureThreshold: number, openMs: number, now: () => number = () => performance.now()) {
    this.failureThreshold = failureThreshold;
    this.openMs = openMs;
    this.now = now;
  }

  /** The current state, taking the clock into account. */
  get state(): State {
    if (this.#state === "OPEN" && this.now() >= this.#openedAt + this.openMs) this.#state = "HALF_OPEN";
    return this.#state;
  }

  /** Runs the action, or rejects with `CircuitOpenError` without running it. */
  async call<T>(action: () => Promise<T>): Promise<T> {
    const trial = this.#admit();
    try {
      const result = await action();
      this.#record(trial, false);
      return result;
    } catch (error) {
      this.#record(trial, true);
      throw error;
    }
  }

  /** Whether this call is the trial. */
  #admit(): boolean {
    const { state } = this;
    if (state === "OPEN" || this.#trialRunning) throw new CircuitOpenError();
    this.#trialRunning = state === "HALF_OPEN";
    return this.#trialRunning;
  }

  #record(trial: boolean, failed: boolean): void {
    if (trial) this.#trialRunning = false;
    else if (this.#state !== "CLOSED") return; // a call from before the circuit opened
    this.#failures = failed ? this.#failures + 1 : 0;
    if (failed && (trial || this.#failures >= this.failureThreshold)) {
      this.#state = "OPEN";
      this.#openedAt = this.now();
    } else {
      this.#state = "CLOSED";
    }
  }
}

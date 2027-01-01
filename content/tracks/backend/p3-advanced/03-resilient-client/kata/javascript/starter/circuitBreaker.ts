export type State = "CLOSED" | "OPEN" | "HALF_OPEN";

/** Stops calling a dependency that keeps failing. */
export class CircuitBreaker {
  readonly failureThreshold: number;
  readonly openMs: number;
  /** The time in ms. */
  readonly now: () => number;

  constructor(failureThreshold: number, openMs: number, now: () => number = () => performance.now()) {
    this.failureThreshold = failureThreshold;
    this.openMs = openMs;
    this.now = now;
  }

  /** The current state, taking the clock into account. */
  get state(): State {
    throw new Error("todo return the current state");
  }

  /** Runs the action, or rejects with `CircuitOpenError` without running it. */
  async call<T>(action: () => Promise<T>): Promise<T> {
    throw new Error(`todo run ${action.name} through the state machine`);
  }
}

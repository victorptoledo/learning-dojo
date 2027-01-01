import type { Verdict } from "./models.ts";

/** Walks a progressive rollout step by step, driven by the verdicts on the canary. */
export class RolloutController {
  readonly #steps: readonly number[];
  #index = -1;
  #rolledBack = false;

  constructor(steps: readonly number[]) {
    const increasing = steps.every((step, i) => step > (steps[i - 1] ?? 0));
    if (!increasing || steps.at(-1) !== 100) {
      throw new RangeError(`the steps must increase from 1 or more up to 100: ${steps}`);
    }
    this.#steps = [...steps];
  }

  /** How much of the traffic the new release gets. */
  get percent(): number {
    return this.#steps[this.#index] ?? 0;
  }

  get finished(): boolean {
    return this.percent === 100;
  }

  /** Moves as the verdict says, and returns the new percentage. */
  apply({ decision }: Verdict): number {
    if (decision === "PROMOTE") {
      if (this.#rolledBack) throw new Error("rolled back: reset before promoting again");
      this.#index = Math.min(this.#index + 1, this.#steps.length - 1);
    } else if (decision === "ROLLBACK") {
      this.#index = -1;
      this.#rolledBack = true;
    }
    return this.percent;
  }

  /** A new release starts from zero. */
  reset(): void {
    this.#index = -1;
    this.#rolledBack = false;
  }
}

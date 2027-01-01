import type { Verdict } from "./models.ts";

/** Walks a progressive rollout step by step, driven by the verdicts on the canary. */
export class RolloutController {
  constructor(steps: readonly number[]) {
    throw new Error(`todo check the plan ${steps} and keep a copy of it`);
  }

  /** How much of the traffic the new release gets. */
  get percent(): number {
    throw new Error("todo return the current step, 0 at the start");
  }

  get finished(): boolean {
    throw new Error("todo say if the rollout is at 100");
  }

  /** Moves as the verdict says, and returns the new percentage. */
  apply({ decision }: Verdict): number {
    throw new Error(`todo ${decision}`);
  }

  /** A new release starts from zero. */
  reset(): void {
    throw new Error("todo start again from zero");
  }
}

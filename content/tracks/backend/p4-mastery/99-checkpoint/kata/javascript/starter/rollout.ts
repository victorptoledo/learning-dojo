import type { FlagStore } from "./flags.ts";

/** Decides whether a flag is on for a user. */
export class Rollout {
  readonly flags: FlagStore;

  constructor(flags: FlagStore) {
    this.flags = flags;
  }

  /** The same user always gets the same answer. */
  enabled(flag: string, user: string): boolean {
    throw new Error(`todo look at ${flag}, its allow list and the bucket of ${user}`);
  }
}

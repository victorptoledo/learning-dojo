export const SAGA_CHECKOUT = "saga-checkout";

/** On for `percent`% of the users, and always on for the users in `allow`. */
export interface Flag {
  readonly percent: number;
  readonly allow: ReadonlySet<string>;
}

/** The feature flags, as a flag service would hold them. Operators change them at run time. */
export class FlagStore {
  readonly #flags = new Map<string, Flag>([[SAGA_CHECKOUT, { percent: 0, allow: new Set() }]]);

  get(name: string): Flag | undefined {
    return this.#flags.get(name);
  }

  set(name: string, percent: number, allow: Iterable<string> = []): void {
    this.#flags.set(name, { percent, allow: new Set(allow) });
  }
}

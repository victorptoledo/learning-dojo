import type { Field, Result } from "./query.ts";
import type { Store } from "./store.ts";

/** Validates and executes queries against the schema in the README, batching every level. */
export class Executor {
  readonly #store: Store;
  readonly #maxDepth: number;

  constructor(store: Store, maxDepth: number) {
    this.#store = store;
    this.#maxDepth = maxDepth;
  }

  /** The data and the field errors, or only errors when the query is not valid. */
  async execute(query: readonly Field[]): Promise<Result> {
    throw new Error(`todo validate ${query.length} fields to depth ${this.#maxDepth}, then ask ${this.#store}`);
  }
}

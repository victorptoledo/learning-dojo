import { type ApiRequest, type Reply, Router } from "./http.ts";
import type { SloReport } from "./models.ts";

/** This share of the requests in the window must be good. */
export const OBJECTIVE = 0.99;
export const WINDOW_MS = 60 * 60 * 1000;
/** Page a human when the budget burns at least this many times faster than the SLO allows. */
export const PAGE_BURN_RATE = 14.4;

/** The availability of the accounts API over a sliding window, and its error budget. */
export class SloTracker {
  /** The time in ms. */
  readonly now: () => number;
  #samples: { readonly at: number; readonly good: boolean }[] = [];

  constructor(now: () => number) {
    this.now = now;
  }

  /** One finished request: good unless the server failed it. */
  record(good: boolean): void {
    this.#samples.push({ at: this.now(), good });
  }

  /** What the requests in the window say. */
  report(): SloReport {
    const cutoff = this.now() - WINDOW_MS;
    this.#samples = this.#samples.filter(({ at }) => at > cutoff);
    const total = this.#samples.length;
    const good = this.#samples.filter((sample) => sample.good).length;
    const burnRate = total === 0 ? 0 : (total - good) / total / (1 - OBJECTIVE);
    return {
      total,
      good,
      availability: total === 0 ? 1 : good / total,
      burnRate,
      budgetRemaining: 1 - burnRate,
      paging: burnRate >= PAGE_BURN_RATE,
    };
  }
}

/** A router that records the requests to /accounts. */
export class SloRouter extends Router {
  readonly tracker: SloTracker;

  constructor(tracker: SloTracker) {
    super();
    this.tracker = tracker;
  }

  override async handle(request: ApiRequest): Promise<Reply> {
    if (!request.url.pathname.startsWith("/accounts")) return super.handle(request);
    let good = false;
    try {
      const reply = await super.handle(request);
      good = reply.status < 500;
      return reply;
    } finally {
      this.tracker.record(good);
    }
  }
}

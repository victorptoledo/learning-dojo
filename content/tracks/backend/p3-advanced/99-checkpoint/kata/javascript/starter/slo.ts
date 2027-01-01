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

  constructor(now: () => number) {
    this.now = now;
  }

  /** One finished request: good unless the server failed it. */
  record(good: boolean): void {
    throw new Error(`todo remember the request (${good}) and its time`);
  }

  /** What the requests in the window say. */
  report(): SloReport {
    throw new Error("todo look at the requests in the window");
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
    // TODO: record the request if it is one to /accounts.
    return super.handle(request);
  }
}

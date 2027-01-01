import { Router } from "./http.ts";
import { toProblem } from "./problems.ts";
import type { Tracker } from "./tracker.ts";

/** The HTTP side of the issue tracker. */
export function createApi(tracker: Tracker): Router {
  // TODO: add the five endpoints of the README.
  void tracker;
  return new Router().onError(toProblem);
}

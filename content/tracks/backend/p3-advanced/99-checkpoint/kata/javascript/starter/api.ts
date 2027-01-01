import type { AccountService } from "./accountService.ts";
import type { Router } from "./http.ts";
import { toProblem } from "./problems.ts";
import { SloRouter, type SloTracker } from "./slo.ts";

/** The HTTP side of the API. */
export function createApi(accounts: AccountService, slo: SloTracker): Router {
  // TODO: add the four endpoints.
  void accounts;
  return new SloRouter(slo).onError(toProblem).on("GET", "/slo", () => ({ status: 200, body: slo.report() }));
}

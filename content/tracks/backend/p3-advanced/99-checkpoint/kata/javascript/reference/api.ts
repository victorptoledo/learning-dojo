import type { AccountService } from "./accountService.ts";
import { readJson, type Router } from "./http.ts";
import { parseUpdate } from "./models.ts";
import { badRequest, toProblem, userOf } from "./problems.ts";
import { SloRouter, type SloTracker } from "./slo.ts";

/** The HTTP side of the API. */
export function createApi(accounts: AccountService, slo: SloTracker): Router {
  return new SloRouter(slo)
    .onError(toProblem)
    .on("GET", "/accounts/:id", (request) => ({
      status: 200,
      body: accounts.get(userOf(request), Number(request.params.id)),
    }))
    .on("PATCH", "/accounts/:id", (request) => ({
      status: 200,
      body: accounts.rename(userOf(request), Number(request.params.id), parseUpdate(readJson(request))),
    }))
    .on("GET", "/accounts/:id/entries", (request) => {
      const query = request.url.searchParams;
      const sort = query.get("sort") ?? "-bookedOn";
      const size = Number(query.get("size") ?? 20);
      const id = Number(request.params.id);
      return { status: 200, body: accounts.entries(userOf(request), id, query.get("q") ?? "", sort, size) };
    })
    .on("GET", "/accounts/:id/balance", async (request) => {
      const user = userOf(request);
      const currency = request.url.searchParams.get("in");
      if (!currency) throw badRequest("in must be a currency");
      return { status: 200, body: await accounts.balance(user, Number(request.params.id), currency) };
    })
    .on("GET", "/slo", () => ({ status: 200, body: slo.report() }));
}

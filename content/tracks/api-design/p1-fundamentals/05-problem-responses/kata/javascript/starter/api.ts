import type { Bank, WithdrawalRequest } from "./bank.ts";
import { readJson, Router, type Reply } from "./http.ts";

/** GET /accounts/{id} and POST /accounts/{id}/withdrawals. */
export function createApi(bank: Bank): Router {
  // TODO: check the body, let the errors go, answer 201, and make every error a problem detail.
  const answer = (action: () => object): Reply => {
    try {
      return { status: 200, body: action() };
    } catch (error) {
      return { status: 200, body: { error: String(error) } };
    }
  };
  return new Router()
    .on("GET", "/accounts/:id", ({ params }) => answer(() => bank.account(params.id)))
    .on("POST", "/accounts/:id/withdrawals", (request) =>
      answer(() => bank.withdraw(request.params.id, readJson(request) as WithdrawalRequest)),
    );
}

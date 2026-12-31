import { parseWithdrawal, type Bank } from "./bank.ts";
import { readJson, Router } from "./http.ts";
import { toProblem } from "./problems.ts";

/** GET /accounts/{id} and POST /accounts/{id}/withdrawals. Errors are `toProblem`'s job. */
export function createApi(bank: Bank): Router {
  return new Router()
    .onError(toProblem)
    .on("GET", "/accounts/:id", ({ params }) => ({ status: 200, body: bank.account(params.id) }))
    .on("POST", "/accounts/:id/withdrawals", (request) => {
      const withdrawal = bank.withdraw(request.params.id, parseWithdrawal(readJson(request)));
      return { status: 201, headers: { Location: `${request.url}/${withdrawal.id}` }, body: withdrawal };
    });
}

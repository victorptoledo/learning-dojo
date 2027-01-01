import { Router } from "./http.ts";
import type { PaymentService } from "./paymentService.ts";
import { toProblem } from "./problems.ts";

/** POST /payments. */
export function createApi(payments: PaymentService): Router {
  // TODO: add POST /payments.
  void payments;
  return new Router().onError(toProblem);
}

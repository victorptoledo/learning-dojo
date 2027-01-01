import type { CheckoutSaga } from "./checkoutSaga.ts";
import { Router } from "./http.ts";
import type { LegacyCheckout } from "./legacyCheckout.ts";
import type { Orders } from "./orders.ts";
import { toProblem } from "./problems.ts";
import type { Rollout } from "./rollout.ts";

/** The HTTP side of the checkout. */
export function createApi(rollout: Rollout, saga: CheckoutSaga, legacy: LegacyCheckout, orders: Orders): Router {
  // TODO: add POST /checkout and GET /orders/:id.
  void [rollout, saga, legacy, orders];
  return new Router().onError(toProblem);
}

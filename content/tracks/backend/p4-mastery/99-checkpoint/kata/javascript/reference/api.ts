import type { CheckoutSaga } from "./checkoutSaga.ts";
import { SAGA_CHECKOUT } from "./flags.ts";
import { HttpError, readJson, Router } from "./http.ts";
import type { LegacyCheckout } from "./legacyCheckout.ts";
import { type OrderView, parseCheckout } from "./models.ts";
import type { Orders } from "./orders.ts";
import { toProblem } from "./problems.ts";
import type { Rollout } from "./rollout.ts";

/** The HTTP side of the checkout. */
export function createApi(rollout: Rollout, saga: CheckoutSaga, legacy: LegacyCheckout, orders: Orders): Router {
  return new Router()
    .onError(toProblem)
    .on("POST", "/checkout", async (request) => {
      const user = request.headers["x-user"];
      if (typeof user !== "string" || user === "") throw new HttpError(400, "send an X-User");
      const checkout = parseCheckout(readJson(request));
      const useSaga = rollout.enabled(SAGA_CHECKOUT, user);
      const result = useSaga ? await saga.start(checkout) : legacy.checkout(checkout);
      return { status: result.status === "CONFIRMED" ? 201 : 422, body: result };
    })
    .on("GET", "/orders/:id", (request) => {
      const order = orders.find(Number(request.params.id));
      if (!order) throw new HttpError(404, "order not found");
      const { id, customer, customerName, status, reason } = order;
      // The backfill has not reached the rows without a customer yet.
      const view: OrderView = { id, customer: customer ?? customerName, status, reason };
      return { status: 200, body: view };
    });
}

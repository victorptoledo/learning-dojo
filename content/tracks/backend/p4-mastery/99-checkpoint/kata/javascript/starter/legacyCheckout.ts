import type { CheckoutRequest, CheckoutResult } from "./models.ts";
import type { Orders } from "./orders.ts";

/**
 * The checkout of the monolith still serves the users outside the rollout. In the real monolith, stock
 * and payments were local tables in this same transaction; here it simply confirms the order.
 */
export class LegacyCheckout {
  readonly #orders: Orders;

  constructor(orders: Orders) {
    this.#orders = orders;
  }

  checkout(request: CheckoutRequest): CheckoutResult {
    // TODO: this writer knows only the old column.
    const orderId = this.#orders.add(request, request.customerName, null, "CONFIRMED");
    return { orderId, status: "CONFIRMED", reason: null, path: "legacy" };
  }
}

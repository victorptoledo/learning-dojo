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
    // Every writer fills both columns during the migration, or the backfill never finishes.
    const orderId = this.#orders.add(request, request.customerName, request.customerName, "CONFIRMED");
    return { orderId, status: "CONFIRMED", reason: null, path: "legacy" };
  }
}

import type { CheckoutRequest, CheckoutResult } from "./models.ts";
import type { Orders } from "./orders.ts";
import type { SagaStore } from "./sagas.ts";
import type { Inventory, Payments, Shipping } from "./services.ts";

/** The new checkout: an orchestrated saga over the inventory, payment and shipping services. */
export class CheckoutSaga {
  readonly orders: Orders;
  readonly sagas: SagaStore;
  readonly inventory: Inventory;
  readonly payments: Payments;
  readonly shipping: Shipping;

  constructor(orders: Orders, sagas: SagaStore, inventory: Inventory, payments: Payments, shipping: Shipping) {
    this.orders = orders;
    this.sagas = sagas;
    this.inventory = inventory;
    this.payments = payments;
    this.shipping = shipping;
  }

  async start(request: CheckoutRequest): Promise<CheckoutResult> {
    throw new Error(`todo add the order for ${request.sku} and its saga, and run it`);
  }

  /** Runs a saga on from the step it was saved at. A finished one only reports its result. */
  async resume(sagaId: string): Promise<CheckoutResult> {
    throw new Error(`todo run ${sagaId} on`);
  }

  /** Resumes every saga that is not finished; a scheduler would call this every minute. */
  async resumeStuck(): Promise<number> {
    throw new Error("todo resume the sagas that are not finished");
  }
}

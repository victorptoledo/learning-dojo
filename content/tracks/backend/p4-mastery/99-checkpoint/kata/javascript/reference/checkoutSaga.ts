import type { CheckoutRequest, CheckoutResult } from "./models.ts";
import type { Orders } from "./orders.ts";
import { fail, isFinished, moveTo, newSaga, type Saga, type SagaStep, type SagaStore } from "./sagas.ts";
import { type Inventory, type Payments, type Shipping, StepFailed } from "./services.ts";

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
    const orderId = this.orders.add(request, request.customerName, request.customerName, "PENDING");
    const saga = newSaga(orderId, request);
    this.sagas.save(saga);
    return this.#run(saga);
  }

  /** Runs a saga on from the step it was saved at. A finished one only reports its result. */
  async resume(sagaId: string): Promise<CheckoutResult> {
    return this.#run(this.sagas.get(sagaId));
  }

  /** Resumes every saga that is not finished; a scheduler would call this every minute. */
  async resumeStuck(): Promise<number> {
    const stuck = this.sagas.all().filter((saga) => !isFinished(saga));
    for (const saga of stuck) await this.#run(saga);
    return stuck.length;
  }

  async #run(saga: Saga): Promise<CheckoutResult> {
    // Each save stands on its own, so a crash leaves the last saved step.
    while (!isFinished(saga)) {
      try {
        saga = moveTo(saga, await this.#runStep(saga));
      } catch (error) {
        if (!(error instanceof StepFailed)) throw error;
        saga = fail(saga, error.message);
      }
      this.sagas.save(saga);
    }
    const order = this.orders.find(saga.orderId);
    if (!order) throw new Error(`no order ${saga.orderId}`);
    return { orderId: order.id, status: order.status, reason: order.reason, path: "saga" };
  }

  /** Runs the current step and gives the next one. */
  async #runStep({ id, orderId, request, step, failedAt, reason }: Saga): Promise<SagaStep> {
    switch (step) {
      case "RESERVING":
        await this.inventory.reserve(id, request.sku, request.quantity);
        return "CHARGING";
      // ... one case for each of the other steps
      case "CHARGING":
        await this.payments.charge(id, request.totalCents);
        return "SHIPPING";
      case "SHIPPING":
        await this.shipping.schedule(id, request.address);
        this.orders.setStatus(orderId, "CONFIRMED");
        return "DONE";
      case "COMPENSATING":
        // Newest first, and safe to run again.
        if (failedAt === "SHIPPING") await this.payments.refund(id);
        if (failedAt === "SHIPPING" || failedAt === "CHARGING") await this.inventory.release(id);
        this.orders.setStatus(orderId, "CANCELLED", reason);
        return "COMPENSATED";
      default:
        return step;
    }
  }
}

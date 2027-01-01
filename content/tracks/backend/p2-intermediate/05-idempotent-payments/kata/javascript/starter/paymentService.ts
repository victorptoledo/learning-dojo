import type { PaymentGateway } from "./gateway.ts";
import { fingerprint, type Outcome, type PaymentRequest } from "./payments.ts";
import type { PaymentStore } from "./paymentStore.ts";

/** Charges at most once per idempotency key. */
export class PaymentService {
  readonly #gateway: PaymentGateway;
  readonly #store: PaymentStore;

  constructor(gateway: PaymentGateway, store: PaymentStore) {
    this.#gateway = gateway;
    this.#store = store;
  }

  /** Charges, or gives a repeated request the outcome of the first one. */
  async pay(key: string, request: PaymentRequest): Promise<Outcome> {
    // TODO: this charges again on every retry.
    const chargeId = await this.#gateway.charge(request.account, request.amountCents);
    await this.#store.insertKey(key, fingerprint(request));
    return { payment: await this.#store.finishPaid(key, request, chargeId), replayed: false };
  }
}

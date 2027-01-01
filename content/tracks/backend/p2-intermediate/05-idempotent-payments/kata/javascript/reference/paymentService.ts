import type { PaymentGateway } from "./gateway.ts";
import { Declined, fingerprint, InProgress, KeyReused, type Outcome, type PaymentRequest } from "./payments.ts";
import { DuplicateKey, type PaymentStore } from "./paymentStore.ts";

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
    try {
      await this.#store.insertKey(key, fingerprint(request));
    } catch (error) {
      if (error instanceof DuplicateKey) return this.#replay(key, request);
      throw error;
    }
    let chargeId: string;
    try {
      chargeId = await this.#gateway.charge(request.account, request.amountCents);
    } catch (error) {
      if (error instanceof Declined) await this.#store.finishDeclined(key, error.message);
      throw error;
    }
    return { payment: await this.#store.finishPaid(key, request, chargeId), replayed: false };
  }

  async #replay(key: string, request: PaymentRequest): Promise<Outcome> {
    const record = await this.#store.findKey(key);
    if (record && record.fingerprint !== fingerprint(request)) throw new KeyReused();
    if (record?.payment) return { payment: record.payment, replayed: true };
    if (record?.declined !== undefined) throw new Declined(record.declined);
    throw new InProgress();
  }
}

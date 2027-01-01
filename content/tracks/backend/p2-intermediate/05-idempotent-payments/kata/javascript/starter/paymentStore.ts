import { setImmediate as roundTrip } from "node:timers/promises";
import type { Payment, PaymentRequest } from "./payments.ts";

/** What happened to one key. Neither paid nor declined: the first request is still running. */
export interface KeyRecord {
  readonly fingerprint: string;
  readonly payment?: Payment;
  readonly declined?: string;
}

/** The key is already there, as with a primary key. */
export class DuplicateKey extends Error {
  constructor(key: string) {
    super(`the key ${key} is already there`);
  }
}

/** Stands for the database: every method is one short transaction. Written for you. */
export class PaymentStore {
  readonly #keys = new Map<string, KeyRecord>();
  #nextId = 1;

  /** Inserts a key that is still running, or rejects with `DuplicateKey`. */
  async insertKey(key: string, fingerprint: string): Promise<void> {
    await roundTrip();
    if (this.#keys.has(key)) throw new DuplicateKey(key);
    this.#keys.set(key, { fingerprint });
  }

  async findKey(key: string): Promise<KeyRecord | undefined> {
    await roundTrip();
    return this.#keys.get(key);
  }

  /** Saves the payment and finishes the key, in one transaction. */
  async finishPaid(key: string, { account, amountCents }: PaymentRequest, chargeId: string): Promise<Payment> {
    await roundTrip();
    const record = this.#running(key);
    const payment = { id: this.#nextId++, account, amountCents, chargeId };
    this.#keys.set(key, { ...record, payment });
    return payment;
  }

  async finishDeclined(key: string, message: string): Promise<void> {
    await roundTrip();
    this.#keys.set(key, { ...this.#running(key), declined: message });
  }

  #running(key: string): KeyRecord {
    const record = this.#keys.get(key);
    if (!record) throw new Error(`the key ${key} was not inserted`);
    return record;
  }
}

/** The card processor, the clock, the requests and the errors. Written for you. */
import { setTimeout as sleep } from "node:timers/promises";
import { HttpError } from "./http.ts";

export interface PaymentRequest {
  readonly account: string;
  readonly amountCents: number;
}

export interface RefundRequest {
  readonly paymentId: string;
  readonly amountCents: number;
}

/** Checks the JSON of a payment. The fields of the result are always in the same order. */
export function parsePayment(value: unknown): PaymentRequest {
  return { account: textOf(value, "account"), amountCents: amountOf(value) };
}

/** Checks the JSON of a refund. The fields of the result are always in the same order. */
export function parseRefund(value: unknown): RefundRequest {
  return { paymentId: textOf(value, "paymentId"), amountCents: amountOf(value) };
}

function fieldOf(value: unknown, name: string): unknown {
  return ((value ?? {}) as Record<string, unknown>)[name];
}

function textOf(value: unknown, name: string): string {
  const text = fieldOf(value, name);
  if (typeof text !== "string" || text.trim() === "") throw new HttpError(400, `${name} must not be blank`);
  return text;
}

function amountOf(value: unknown): number {
  const amount = fieldOf(value, "amountCents");
  if (typeof amount !== "number" || !Number.isSafeInteger(amount) || amount <= 0) {
    throw new HttpError(400, "amountCents must be a whole number above 0");
  }
  return amount;
}

/** 400: the request has no Idempotency-Key header, or a blank one. */
export class KeyMissing extends Error {
  constructor() {
    super("this operation needs an Idempotency-Key header");
  }
}

/** 422: the key was already used for a different request. */
export class KeyReused extends Error {
  constructor(key: string) {
    super(`idempotency key ${key} was already used for a different request`);
  }
}

/** 409: the first request with this key has not finished yet. */
export class RequestInProgress extends Error {
  constructor(key: string) {
    super(`a request with idempotency key ${key} is still being processed`);
  }
}

export class CardDeclined extends Error {}

export class GatewayUnavailable extends Error {
  constructor() {
    super("the card processor did not answer");
  }
}

/** The current time in milliseconds, which the tests can move forward. */
export class Ticker {
  #now = Date.UTC(2026, 5, 1, 9);

  now(): number {
    return this.#now;
  }

  advance(milliseconds: number): void {
    this.#now += milliseconds;
  }
}

/**
 * The card processor. Every successful or declined charge moves money (or at least costs a fee),
 * so the tests count them. Amounts ending in 13 are declined. It is slow, and tests can make the
 * next call fail as if the network dropped.
 */
export class Gateway {
  charges = 0;
  refunds = 0;
  failNextCharge = false;

  /** Charges the account and returns the charge id. */
  async charge({ account, amountCents }: PaymentRequest): Promise<string> {
    await sleep(20);
    if (this.failNextCharge) {
      this.failNextCharge = false;
      throw new GatewayUnavailable();
    }
    this.charges++;
    if (amountCents % 100 === 13) throw new CardDeclined(`card of ${account} declined`);
    return `ch_${this.charges}`;
  }

  /** Refunds part or all of a charge and returns the refund id. */
  async refund(_request: RefundRequest): Promise<string> {
    await sleep(20);
    return `re_${++this.refunds}`;
  }
}

/** Payments and what can go wrong with them. Written for you. */
import { HttpError } from "./http.ts";

/** The body of POST /payments. */
export interface PaymentRequest {
  readonly account: string;
  readonly amountCents: number;
}

export interface Payment extends PaymentRequest {
  readonly id: number;
  readonly chargeId: string;
}

/** The payment, and whether it was made by an earlier request. */
export interface Outcome {
  readonly payment: Payment;
  readonly replayed: boolean;
}

/** Two requests are "the same" when this is equal. */
export function fingerprint({ account, amountCents }: PaymentRequest): string {
  return `${account}:${amountCents}`;
}

/** Checks the JSON of a request, or throws an `HttpError` 400. */
export function parsePayment(value: unknown): PaymentRequest {
  const { account, amountCents } = (value ?? {}) as Partial<Record<keyof PaymentRequest, unknown>>;
  if (typeof account !== "string" || account.trim() === "") throw new HttpError(400, "account must not be blank");
  if (typeof amountCents !== "number" || !Number.isSafeInteger(amountCents) || amountCents <= 0) {
    throw new HttpError(400, "amountCents must be a whole number above 0");
  }
  return { account: account.trim(), amountCents };
}

/** The gateway throws it, and so does `pay`. */
export class Declined extends HttpError {
  constructor(message: string) {
    super(402, message);
  }
}

export class InProgress extends HttpError {
  constructor() {
    super(409, "a request with this Idempotency-Key is still in progress");
  }
}

export class KeyReused extends HttpError {
  constructor() {
    super(422, "this Idempotency-Key was used for a different request");
  }
}

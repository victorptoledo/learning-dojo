/** What the API stores and shows. Written for you. */
import { HttpError } from "./http.ts";

/** What a client sees of an account: not the owner, not the overdraft limit. */
export interface AccountView {
  readonly id: number;
  readonly nickname: string;
  readonly currency: string;
  readonly balanceCents: number;
}

/** A bank account. Only the nickname is the client's to change; the rest belongs to the bank. */
export interface Account extends AccountView {
  /** The user who owns the account (the X-User that the gateway sends). */
  readonly owner: string;
  readonly overdraftLimitCents: number;
}

/** The only thing a client may change on an account. */
export interface AccountUpdate {
  readonly nickname: string;
}

/** Checks the JSON of a PATCH, or throws an `HttpError` 400. */
export function parseUpdate(value: unknown): AccountUpdate {
  const { nickname } = (value ?? {}) as Partial<Record<keyof AccountUpdate, unknown>>;
  if (typeof nickname !== "string" || nickname.trim() === "" || nickname.length > 40) {
    throw new HttpError(400, "nickname must have 1 to 40 characters");
  }
  return { nickname };
}

/** One line of a statement; the amount is in cents, negative for money going out. */
export interface EntryView {
  readonly id: number;
  /** Such as "2026-11-01". */
  readonly bookedOn: string;
  readonly description: string;
  readonly amount: number;
}

/** The balance converted to `currency`; stale when it was converted with an old rate. */
export interface BalanceView {
  readonly currency: string;
  readonly amountCents: number;
  readonly stale: boolean;
}

/** The availability over the window, and what it means for the error budget. */
export interface SloReport {
  readonly total: number;
  readonly good: number;
  readonly availability: number;
  readonly burnRate: number;
  readonly budgetRemaining: number;
  readonly paging: boolean;
}

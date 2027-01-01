/** Orders, events and what can go wrong with them. Written for you. */
import { HttpError } from "./http.ts";

export const MAX_ATTEMPTS = 3;

/** The body of POST /orders. */
export interface NewOrder {
  readonly customer: string;
  readonly totalCents: number;
}

export interface Order extends NewOrder {
  readonly id: number;
}

/** An event waiting to be published, written together with the change it describes. */
export interface OutboxEvent {
  readonly id: number;
  readonly eventId: string;
  readonly type: string;
  readonly payload: string;
  readonly publishedAt: Date | null;
  readonly attempts: number;
}

export function markPublished(event: OutboxEvent, at: Date): OutboxEvent {
  return { ...event, publishedAt: at };
}

export function markFailed(event: OutboxEvent): OutboxEvent {
  return { ...event, attempts: event.attempts + 1 };
}

/** Parked for a human after MAX_ATTEMPTS failures. */
export function isDead({ attempts }: OutboxEvent): boolean {
  return attempts >= MAX_ATTEMPTS;
}

/** One relay run: how many events went out, and whether the run stopped on a failure. */
export interface RelayResult {
  readonly published: number;
  readonly failed: boolean;
}

export class OrderRefused extends HttpError {
  constructor(customer: string) {
    super(422, `orders from ${customer} are refused`);
  }
}

/** The event id is already in the table of processed events. */
export class DuplicateEvent extends Error {
  constructor(eventId: string) {
    super(`the event ${eventId} was already processed`);
  }
}

/** Checks the JSON of a new order, or throws an `HttpError` 400. */
export function parseOrder(value: unknown): NewOrder {
  const { customer, totalCents } = (value ?? {}) as Partial<Record<keyof NewOrder, unknown>>;
  if (typeof customer !== "string" || customer.trim() === "") throw new HttpError(400, "customer must not be blank");
  if (typeof totalCents !== "number" || !Number.isSafeInteger(totalCents) || totalCents <= 0) {
    throw new HttpError(400, "totalCents must be a whole number above 0");
  }
  return { customer: customer.trim(), totalCents };
}

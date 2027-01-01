/** What a checkout gets and gives. Written for you. */
import { HttpError } from "./http.ts";

export type OrderStatus = "PENDING" | "CONFIRMED" | "CANCELLED";

/** The body of POST /checkout. */
export interface CheckoutRequest {
  readonly customerName: string;
  readonly sku: string;
  readonly quantity: number;
  readonly totalCents: number;
  readonly address: string;
}

export interface CheckoutResult {
  readonly orderId: number;
  readonly status: OrderStatus;
  readonly reason: string | null;
  /** Which implementation served the checkout. */
  readonly path: "saga" | "legacy";
}

export interface OrderView {
  readonly id: number;
  readonly customer: string;
  readonly status: OrderStatus;
  readonly reason: string | null;
}

/** Checks the JSON of a request, or throws an `HttpError` 400. */
export function parseCheckout(value: unknown): CheckoutRequest {
  const body = (value ?? {}) as Partial<Record<keyof CheckoutRequest, unknown>>;
  const text = (name: keyof CheckoutRequest): string => {
    const found = body[name];
    if (typeof found !== "string" || found.trim() === "") throw new HttpError(400, `${name} must not be blank`);
    return found.trim();
  };
  const count = (name: keyof CheckoutRequest): number => {
    const found = body[name];
    if (typeof found !== "number" || !Number.isSafeInteger(found) || found <= 0) {
      throw new HttpError(400, `${name} must be a whole number above 0`);
    }
    return found;
  };
  return {
    customerName: text("customerName"),
    sku: text("sku"),
    quantity: count("quantity"),
    totalCents: count("totalCents"),
    address: text("address"),
  };
}

export const ORDER_STATUSES = ["PENDING", "PAID", "SHIPPED", "CANCELLED"] as const;
export type OrderStatus = (typeof ORDER_STATUSES)[number];

/** An order. Totals are in cents, and `createdAt` is an ISO 8601 time in UTC. */
export interface Order {
  readonly id: number;
  readonly customer: string;
  readonly status: OrderStatus;
  readonly totalCents: number;
  readonly createdAt: string;
}

/** What a client sends to place an order. */
export type OrderRequest = Pick<Order, "customer" | "totalCents">;

export interface FieldError {
  /** A JSON pointer to the field, such as `#/customer`. */
  readonly pointer: string;
  readonly detail: string;
}

/** A request with fields that are missing or wrong. */
export class InvalidRequest extends Error {
  readonly errors: readonly FieldError[];

  constructor(errors: readonly FieldError[]) {
    super("invalid request");
    this.errors = errors;
  }
}

export class OrderNotFound extends Error {
  constructor(id: number) {
    super(`order ${id} does not exist`);
  }
}

export class OrderNotCancellable extends Error {
  constructor({ id, status }: Order) {
    super(`order ${id} is ${status} and can no longer be cancelled`);
  }
}

/** A query parameter with a value the API does not accept. */
export class InvalidParameter extends Error {
  readonly parameter: string;

  constructor(parameter: string, message: string) {
    super(message);
    this.parameter = parameter;
  }
}

/** Checks the JSON of a request: throws an `InvalidRequest` with every field that is wrong. */
export function parseOrder(value: unknown): OrderRequest {
  const { totalCents, customer } = (value ?? {}) as Partial<Record<keyof OrderRequest, unknown>>;
  const errors: FieldError[] = [];
  if (!Number.isSafeInteger(totalCents) || (totalCents as number) <= 0) {
    errors.push({ pointer: "#/totalCents", detail: "must be a whole number above 0" });
  }
  if (typeof customer !== "string" || customer.trim() === "") {
    errors.push({ pointer: "#/customer", detail: "must not be blank" });
  }
  if (errors.length > 0) throw new InvalidRequest(errors);
  return { totalCents, customer } as OrderRequest;
}

/**
 * The orders, in memory. Written for you. Seeded with 30 orders (ids 1 to 30) of customers cust-1
 * to cust-3, in every status, created on 2026-03-01 in a shuffled order.
 */
export class OrderStore {
  readonly #orders = new Map<number, Order>();

  constructor() {
    for (let id = 1; id <= 30; id++) {
      this.#orders.set(id, {
        id,
        customer: `cust-${(id % 3) + 1}`,
        status: ORDER_STATUSES[id % 4] ?? "PENDING",
        totalCents: 1000 + (id % 5) * 500,
        createdAt: new Date(Date.UTC(2026, 2, 1, (id * 11) % 30)).toISOString(),
      });
    }
  }

  /** Every order, by id. Filtering, sorting and paging are the API's job. */
  all(): Order[] {
    return [...this.#orders.values()];
  }

  find(id: number): Order {
    const order = this.#orders.get(id);
    if (!order) throw new OrderNotFound(id);
    return order;
  }

  place({ customer, totalCents }: OrderRequest): Order {
    const id = this.#orders.size + 1;
    const order: Order = { id, customer, status: "PENDING", totalCents, createdAt: new Date().toISOString() };
    this.#orders.set(id, order);
    return order;
  }

  /** Cancels a pending or paid order; cancelling a cancelled order changes nothing. */
  cancel(id: number): Order {
    const order = this.find(id);
    if (order.status === "SHIPPED") throw new OrderNotCancellable(order);
    const cancelled: Order = { ...order, status: "CANCELLED" };
    this.#orders.set(id, cancelled);
    return cancelled;
  }
}

export type OrderStatus = "PLACED" | "INVOICED" | "PAID";

/** One product in an order. */
export interface OrderLine {
  readonly sku: string;
  readonly quantity: number;
  readonly unitPriceCents: number;
}

/** An order and where it is in its life. */
export class Order {
  readonly id: string;
  readonly customer: string;
  readonly lines: readonly OrderLine[];
  #status: OrderStatus = "PLACED";
  #invoiceId: string | undefined;

  constructor(id: string, customer: string, lines: readonly OrderLine[]) {
    if (lines.length === 0) throw new RangeError("an order needs at least one line");
    for (const line of lines) {
      if (line.quantity <= 0 || line.unitPriceCents < 0) throw new RangeError(`bad line for ${line.sku}`);
    }
    this.id = id;
    this.customer = customer;
    this.lines = [...lines];
  }

  get status(): OrderStatus {
    return this.#status;
  }

  get invoiceId(): string | undefined {
    return this.#invoiceId;
  }

  markInvoiced(invoiceId: string): void {
    this.#require("PLACED");
    this.#invoiceId = invoiceId;
    this.#status = "INVOICED";
  }

  markPaid(): void {
    this.#require("INVOICED");
    this.#status = "PAID";
  }

  #require(status: OrderStatus): void {
    if (this.#status !== status) throw new Error(`order ${this.id} is ${this.#status}`);
  }
}

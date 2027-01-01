import type { Customer } from "./customer.ts";
import type { OrderLine } from "./orderLine.ts";

/** An order. Everything is public; the rules are somewhere else. */
export class Order {
  id: string;
  customer: Customer;
  currency: string;
  status = "draft";
  lines: OrderLine[] = [];
  totalCents = 0;

  constructor(id: string, customer: Customer, currency: string) {
    this.id = id;
    this.customer = customer;
    this.currency = currency;
  }
}

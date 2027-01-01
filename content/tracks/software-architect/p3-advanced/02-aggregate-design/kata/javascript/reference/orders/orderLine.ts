import { Money } from "./money.ts";

/** A line inside the order aggregate; only the root creates and replaces them. */
export interface OrderLine {
  readonly sku: string;
  readonly quantity: number;
  readonly unitPrice: Money;
}

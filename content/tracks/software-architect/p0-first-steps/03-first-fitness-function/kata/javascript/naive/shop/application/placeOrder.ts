import { type Order, totalCents } from "../domain/order.ts";
import { PriceConverter } from "../domain/priceConverter.ts";
import { OrderTable } from "../infra/orderTable.ts";

/** The use case: price an order in euros and store it. */
export class PlaceOrder {
  readonly #table: OrderTable;
  readonly #converter: PriceConverter;

  constructor(table: OrderTable, converter: PriceConverter) {
    this.#table = table;
    this.#converter = converter;
  }

  /** Stores the order and returns its total in euro cents. */
  place(order: Order): number {
    const totalEuroCents = this.#converter.toEuroCents(totalCents(order), order.currency);
    this.#table.insert({ id: order.id, lineCount: order.lines.length, totalEuroCents });
    return totalEuroCents;
  }
}

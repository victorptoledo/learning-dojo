import { PlaceOrder } from "./application/placeOrder.ts";
import { PriceConverter } from "./domain/priceConverter.ts";
import { OrderTable } from "./infra/orderTable.ts";

/** The composition root: the one place that knows every folder and wires them together. */
export function placeOrder(table: OrderTable): PlaceOrder {
  return new PlaceOrder(table, new PriceConverter());
}

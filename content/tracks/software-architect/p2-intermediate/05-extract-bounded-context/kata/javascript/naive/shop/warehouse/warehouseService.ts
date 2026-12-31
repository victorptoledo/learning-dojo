import type { Stock } from "./api/stock.ts";
import { type StockItem, StockItems } from "./stockItems.ts";

/** Looks after the shelves. */
export class WarehouseService implements Stock {
  readonly #items: StockItems;

  constructor(items: StockItems) {
    this.#items = items;
  }

  reserve(sku: string, quantity: number): boolean {
    const item = this.#items.find(sku);
    if (!item || quantity < 1 || item.onHand < quantity) return false;
    this.#items.save({ ...item, onHand: item.onHand - quantity });
    return true;
  }

  receive(sku: string, quantity: number): void {
    if (quantity < 1) throw new RangeError(`bad quantity ${quantity}`);
    const item = this.#item(sku);
    this.#items.save({ ...item, onHand: item.onHand + quantity });
  }

  pickLocation(sku: string): string {
    return this.#item(sku).bin;
  }

  stock(sku: string): number {
    return this.#item(sku).onHand;
  }

  #item(sku: string): StockItem {
    const item = this.#items.find(sku);
    if (!item) throw new RangeError(`unknown sku ${sku}`);
    return item;
  }
}

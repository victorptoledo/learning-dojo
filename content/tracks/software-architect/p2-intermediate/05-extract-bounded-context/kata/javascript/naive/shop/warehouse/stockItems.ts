/** A product as the warehouse sees it: something with a weight, a place and a count. */
export interface StockItem {
  readonly sku: string;
  readonly weightGrams: number;
  readonly bin: string;
  readonly onHand: number;
}

/** The warehouse's own store. */
export class StockItems {
  readonly #items = new Map<string, StockItem>();

  save(item: StockItem): void {
    this.#items.set(item.sku, item);
  }

  find(sku: string): StockItem | undefined {
    return this.#items.get(sku);
  }
}

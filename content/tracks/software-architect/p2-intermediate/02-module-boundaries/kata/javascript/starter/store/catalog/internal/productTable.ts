/** A row of the catalogue's own table. Do not change it. */
export interface ProductRow {
  readonly sku: string;
  readonly title: string;
  readonly priceCents: number;
  readonly weightGrams: number;
  readonly supplierCode: string;
}

/** The catalogue's table. Do not change it. */
export class ProductTable {
  readonly #rows: ReadonlyMap<string, ProductRow>;

  constructor(products: readonly ProductRow[]) {
    this.#rows = new Map(products.map((row) => [row.sku, row]));
  }

  find(sku: string): ProductRow | undefined {
    return this.#rows.get(sku);
  }
}

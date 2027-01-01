import type { Catalog, ProductView } from "../api/catalog.ts";
import { ProductTable } from "./productTable.ts";

/** Provides the catalogue's api over its own table. */
export class CatalogService implements Catalog {
  readonly #table: ProductTable;

  constructor(table: ProductTable) {
    this.#table = table;
  }

  product(sku: string): ProductView | undefined {
    const row = this.#table.find(sku);
    if (!row) return undefined;
    return { sku: row.sku, name: row.title, priceCents: row.priceCents, weightGrams: row.weightGrams };
  }
}

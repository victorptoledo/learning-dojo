import type { ProductRow } from "../internal/productTable.ts";

/** A product as other modules see it. */
export interface ProductView {
  readonly sku: string;
  readonly name: string;
  readonly priceCents: number;
  readonly weightGrams: number;
}

/** What the catalogue publishes. */
export interface Catalog {
  product(sku: string): ProductView | undefined;
}

export function viewOf(row: ProductRow): ProductView {
  return { sku: row.sku, name: row.title, priceCents: row.priceCents, weightGrams: row.weightGrams };
}

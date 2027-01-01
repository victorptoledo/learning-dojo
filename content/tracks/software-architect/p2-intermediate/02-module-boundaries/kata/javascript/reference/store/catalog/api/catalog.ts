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

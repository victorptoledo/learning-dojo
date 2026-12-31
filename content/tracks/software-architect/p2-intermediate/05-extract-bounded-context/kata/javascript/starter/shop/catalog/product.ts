/** The legacy product: one type for everybody. After the split it is only an import format. */
export interface Product {
  readonly sku: string;
  name: string;
  description: string;
  priceCents: number;
  discontinued: boolean;
  weightGrams: number;
  binLocation: string;
  stockOnHand: number;
}

/** The shared store both services write to. */
export class ProductRepository {
  readonly #products = new Map<string, Product>();

  save(product: Product): void {
    this.#products.set(product.sku, product);
  }

  find(sku: string): Product | undefined {
    return this.#products.get(sku);
  }
}

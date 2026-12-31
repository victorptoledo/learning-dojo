import type { Product as LegacyProduct } from "../catalog/product.ts";

/** A product as sales sees it: something with a name and a price. */
export interface Product {
  readonly sku: string;
  readonly name: string;
  readonly priceCents: number;
  readonly discontinued: boolean;
}

export function productOf({ sku, name, priceCents, discontinued }: LegacyProduct): Product {
  return { sku, name, priceCents, discontinued };
}

/** Sales' own store. */
export class Products {
  readonly #products = new Map<string, Product>();

  save(product: Product): void {
    this.#products.set(product.sku, product);
  }

  find(sku: string): Product | undefined {
    return this.#products.get(sku);
  }
}

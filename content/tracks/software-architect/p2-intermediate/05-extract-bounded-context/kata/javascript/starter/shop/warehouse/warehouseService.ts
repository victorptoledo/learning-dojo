import type { Product, ProductRepository } from "../catalog/product.ts";

export class WarehouseService {
  readonly #products: ProductRepository;

  constructor(products: ProductRepository) {
    this.#products = products;
  }

  receive(sku: string, quantity: number): void {
    if (quantity < 1) throw new RangeError(`bad quantity ${quantity}`);
    this.#product(sku).stockOnHand += quantity;
  }

  pickLocation(sku: string): string {
    return this.#product(sku).binLocation;
  }

  stock(sku: string): number {
    return this.#product(sku).stockOnHand;
  }

  #product(sku: string): Product {
    const product = this.#products.find(sku);
    if (!product) throw new RangeError(`unknown sku ${sku}`);
    return product;
  }
}

import type { Product, ProductRepository } from "../catalog/product.ts";
import type { Order, Quote } from "./documents.ts";

export class SalesService {
  readonly #products: ProductRepository;

  constructor(products: ProductRepository) {
    this.#products = products;
  }

  quote(sku: string, quantity: number): Quote {
    return { sku, quantity, totalCents: this.#product(sku).priceCents * quantity };
  }

  reprice(sku: string, priceCents: number): void {
    this.#product(sku).priceCents = priceCents;
  }

  placeOrder(orderId: string, sku: string, quantity: number): Order {
    if (quantity < 1) throw new RangeError(`bad quantity ${quantity}`);
    const product = this.#product(sku);
    if (product.discontinued) throw new Error(`not for sale: ${sku}`);
    if (product.stockOnHand < quantity) throw new Error(`out of stock: ${sku}`);
    product.stockOnHand -= quantity;
    return { orderId, sku, quantity, totalCents: product.priceCents * quantity };
  }

  #product(sku: string): Product {
    const product = this.#products.find(sku);
    if (!product) throw new RangeError(`unknown sku ${sku}`);
    return product;
  }
}

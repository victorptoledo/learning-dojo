import type { Stock } from "../warehouse/api/stock.ts";
import type { Order, Quote } from "./documents.ts";
import { type Product, Products } from "./products.ts";

export class SalesService {
  readonly #products: Products;
  readonly #stock: Stock;

  constructor(products: Products, stock: Stock) {
    this.#products = products;
    this.#stock = stock;
  }

  quote(sku: string, quantity: number): Quote {
    return { sku, quantity, totalCents: this.#product(sku).priceCents * quantity };
  }

  reprice(sku: string, priceCents: number): void {
    this.#products.save({ ...this.#product(sku), priceCents });
  }

  placeOrder(orderId: string, sku: string, quantity: number): Order {
    if (quantity < 1) throw new RangeError(`bad quantity ${quantity}`);
    const product = this.#product(sku);
    if (product.discontinued) throw new Error(`not for sale: ${sku}`);
    if (!this.#stock.reserve(sku, quantity)) throw new Error(`out of stock: ${sku}`);
    return { orderId, sku, quantity, totalCents: product.priceCents * quantity };
  }

  #product(sku: string): Product {
    const product = this.#products.find(sku);
    if (!product) throw new RangeError(`unknown sku ${sku}`);
    return product;
  }
}

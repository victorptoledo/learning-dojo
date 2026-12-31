import { ProductTable } from "../../catalog/internal/productTable.ts";
import { ShippingService } from "../../shipping/internal/shippingService.ts";
import type { OrderConfirmation, Orders } from "../api/orders.ts";
import { OrderStore } from "./orderStore.ts";

/** Places orders. */
export class OrderService implements Orders {
  readonly #products: ProductTable;
  readonly #store: OrderStore;
  readonly #shipping: ShippingService;

  constructor(products: ProductTable, store: OrderStore, shipping: ShippingService) {
    this.#products = products;
    this.#store = store;
    this.#shipping = shipping;
  }

  place(orderId: string, quantities: ReadonlyMap<string, number>): OrderConfirmation {
    let goodsCents = 0;
    let weightGrams = 0;
    for (const [sku, quantity] of quantities) {
      const product = this.#products.find(sku);
      if (!product) throw new RangeError(`unknown sku ${sku}`);
      if (quantity <= 0) throw new RangeError(`bad quantity for ${sku}`);
      goodsCents += product.priceCents * quantity;
      weightGrams += product.weightGrams * quantity;
    }
    this.#store.record(orderId, weightGrams);
    const { carrier, costCents } = this.#shipping.ship(orderId);
    return { orderId, goodsCents, carrier, shippingCents: costCents };
  }
}

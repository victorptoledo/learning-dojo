import type { Catalog } from "../../catalog/api/catalog.ts";
import type { Shipping } from "../../shipping/api/shipping.ts";
import type { OrderConfirmation, Orders } from "../api/orders.ts";

/** Places orders. */
export class OrderService implements Orders {
  readonly #catalog: Catalog;
  readonly #shipping: Shipping;

  constructor(catalog: Catalog, shipping: Shipping) {
    this.#catalog = catalog;
    this.#shipping = shipping;
  }

  place(orderId: string, quantities: ReadonlyMap<string, number>): OrderConfirmation {
    let goodsCents = 0;
    let weightGrams = 0;
    for (const [sku, quantity] of quantities) {
      const product = this.#catalog.product(sku);
      if (!product) throw new RangeError(`unknown sku ${sku}`);
      if (quantity <= 0) throw new RangeError(`bad quantity for ${sku}`);
      goodsCents += product.priceCents * quantity;
      weightGrams += product.weightGrams * quantity;
    }
    const { carrier, costCents } = this.#shipping.ship(orderId, weightGrams);
    return { orderId, goodsCents, carrier, shippingCents: costCents };
  }
}

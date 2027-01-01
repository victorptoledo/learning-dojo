import type { Catalog } from "./catalog/api/catalog.ts";
import { CatalogService } from "./catalog/internal/catalogService.ts";
import { type ProductRow, ProductTable } from "./catalog/internal/productTable.ts";
import type { Orders } from "./orders/api/orders.ts";
import { OrderService } from "./orders/internal/orderService.ts";
import type { Shipping } from "./shipping/api/shipping.ts";
import { ShippingService } from "./shipping/internal/shippingService.ts";

/** The wired store, as other code sees it: three apis. Do not change it. */
export interface Store {
  readonly catalog: Catalog;
  readonly orders: Orders;
  readonly shipping: Shipping;
}

/** The composition root: it may know every module's internals, nothing else may. */
export function createStore(products: readonly ProductRow[]): Store {
  const catalog = new CatalogService(new ProductTable(products));
  const shipping = new ShippingService();
  return { catalog, orders: new OrderService(catalog, shipping), shipping };
}

import type { Catalog } from "./catalog/api/catalog.ts";
import { CatalogService } from "./catalog/internal/catalogService.ts";
import { type ProductRow, ProductTable } from "./catalog/internal/productTable.ts";
import type { Orders } from "./orders/api/orders.ts";
import { OrderService } from "./orders/internal/orderService.ts";
import { OrderStore } from "./orders/internal/orderStore.ts";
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
  const table = new ProductTable(products);
  const orderStore = new OrderStore();
  const shipping = new ShippingService(orderStore);
  return { catalog: new CatalogService(table), orders: new OrderService(table, orderStore, shipping), shipping };
}

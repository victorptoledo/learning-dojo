import type { Product as LegacyProduct } from "./catalog/product.ts";
import { Products } from "./sales/products.ts";
import { SalesService } from "./sales/salesService.ts";
import { StockItems } from "./warehouse/stockItems.ts";
import { WarehouseService } from "./warehouse/warehouseService.ts";

/** The wired shop. Do not change it. */
export interface Shop {
  readonly sales: SalesService;
  readonly warehouse: WarehouseService;
}

/** The composition root. */
export function createShop(legacy: readonly LegacyProduct[]): Shop {
  const products = new Products();
  const items = new StockItems();
  for (const { sku, name, priceCents, discontinued, weightGrams, binLocation, stockOnHand } of legacy) {
    products.save({ sku, name, priceCents, discontinued });
    items.save({ sku, weightGrams, bin: binLocation, onHand: stockOnHand });
  }
  const warehouse = new WarehouseService(items);
  return { sales: new SalesService(products, warehouse), warehouse };
}

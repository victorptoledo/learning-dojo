import type { Product as LegacyProduct } from "./catalog/product.ts";
import { ProductRepository } from "./catalog/product.ts";
import { SalesService } from "./sales/salesService.ts";
import { WarehouseService } from "./warehouse/warehouseService.ts";

/** The wired shop. Do not change it. */
export interface Shop {
  readonly sales: SalesService;
  readonly warehouse: WarehouseService;
}

/** The composition root. */
export function createShop(legacy: readonly LegacyProduct[]): Shop {
  const repository = new ProductRepository();
  for (const product of legacy) repository.save(product);
  return { sales: new SalesService(repository), warehouse: new WarehouseService(repository) };
}

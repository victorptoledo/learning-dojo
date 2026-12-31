import assert from "node:assert/strict";
import { test } from "node:test";
import type { Product as LegacyProduct } from "../shop/catalog/product.ts";
import { createShop } from "../shop/app.ts";
import { Products } from "../shop/sales/products.ts";
import { SalesService } from "../shop/sales/salesService.ts";
import { StockItems } from "../shop/warehouse/stockItems.ts";
import { WarehouseService } from "../shop/warehouse/warehouseService.ts";

const mug: LegacyProduct = {
  sku: "mug",
  name: "Mug",
  description: "A mug",
  priceCents: 800,
  discontinued: false,
  weightGrams: 350,
  binLocation: "A-1",
  stockOnHand: 5,
};
const vase = { ...mug, sku: "vase", name: "Vase", priceCents: 3000, discontinued: true, binLocation: "B-7", stockOnHand: 4 };
const newShop = () => createShop([{ ...mug }, { ...vase }]);

test("quotes and repricing stay in sales", () => {
  const shop = newShop();
  assert.deepEqual(shop.sales.quote("mug", 3), { sku: "mug", quantity: 3, totalCents: 2400 });
  shop.sales.reprice("mug", 900);
  assert.deepEqual(shop.sales.quote("mug", 3), { sku: "mug", quantity: 3, totalCents: 2700 });
  assert.equal(shop.warehouse.stock("mug"), 5);
});

test("the legacy products are split into both contexts", () => {
  const { warehouse } = newShop();
  assert.equal(warehouse.pickLocation("mug"), "A-1");
  assert.equal(warehouse.pickLocation("vase"), "B-7");
  assert.equal(warehouse.stock("vase"), 4);
});

test("an order reserves stock", () => {
  const shop = newShop();
  const order = shop.sales.placeOrder("o-1", "mug", 5);
  assert.deepEqual(order, { orderId: "o-1", sku: "mug", quantity: 5, totalCents: 4000 });
  assert.equal(shop.warehouse.stock("mug"), 0);
  assert.throws(() => shop.sales.placeOrder("o-2", "mug", 1), { message: "out of stock: mug" });
});

test("receiving raises stock", () => {
  const { warehouse } = newShop();
  warehouse.receive("mug", 10);
  assert.equal(warehouse.stock("mug"), 15);
  assert.throws(() => warehouse.receive("mug", 0), RangeError);
  assert.throws(() => warehouse.receive("nope", 1), RangeError);
});

test("bad orders touch no stock", () => {
  const { sales, warehouse } = newShop();
  assert.throws(() => sales.placeOrder("o-3", "vase", 1), { message: "not for sale: vase" });
  assert.throws(() => sales.placeOrder("o-4", "nope", 1), RangeError);
  assert.throws(() => sales.placeOrder("o-5", "mug", 0), RangeError);
  assert.equal(warehouse.stock("vase"), 4);
  assert.equal(warehouse.stock("mug"), 5);
});

test("sales works with any stock", () => {
  const asked: string[] = [];
  const products = new Products();
  products.save({ sku: "pen", name: "Pen", priceCents: 150, discontinued: false });
  const sales = new SalesService(products, { reserve: (sku, quantity) => asked.push(`${sku} x${quantity}`) > 0 });
  assert.equal(sales.placeOrder("o-1", "pen", 4).totalCents, 600);
  assert.deepEqual(asked, ["pen x4"]);
});

test("reserve refuses without changing anything", () => {
  const items = new StockItems();
  items.save({ sku: "pen", weightGrams: 10, bin: "C-2", onHand: 3 });
  const warehouse = new WarehouseService(items);
  assert.equal(warehouse.reserve("pen", 4), false);
  assert.equal(warehouse.reserve("nope", 1), false);
  assert.equal(warehouse.stock("pen"), 3);
  assert.equal(warehouse.reserve("pen", 3), true);
  assert.deepEqual(items.find("pen"), { sku: "pen", weightGrams: 10, bin: "C-2", onHand: 0 });
});

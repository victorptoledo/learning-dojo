import assert from "node:assert/strict";
import { test } from "node:test";
import { scan } from "./gradingGraph.ts";
import { placeOrder } from "../shop/app.ts";
import { PlaceOrder } from "../shop/application/placeOrder.ts";
import type { ExchangeRates } from "../shop/domain/exchangeRates.ts";
import { newOrder } from "../shop/domain/order.ts";
import { PriceConverter } from "../shop/domain/priceConverter.ts";
import { FxApiClient } from "../shop/infra/fxApiClient.ts";
import { FxApiRates } from "../shop/infra/fxApiRates.ts";
import { OrderTable } from "../shop/infra/orderTable.ts";

/** Fake rates: always the same answer, and a list of what was asked. */
function fixedRate(millionths: number): ExchangeRates & { asked: string[] } {
  const asked: string[] = [];
  return {
    asked,
    toEuro: (currency) => {
      asked.push(currency);
      return millionths;
    },
  };
}

test("structure: the domain uses nothing from application or infra", () => {
  const graph = scan("shop");
  assert.ok(graph.has("shop/domain/priceConverter.ts"), "the scan found no shop files");
  const bad = [...graph]
    .filter(([file]) => file.startsWith("shop/domain/"))
    .flatMap(([file, uses]) => [...uses].filter((used) => /^shop\/(infra|application)\//.test(used)).map((used) => `${file} -> ${used}`));
  assert.deepEqual(bad, [], "the domain still uses application or infra");
});

test("structure: ExchangeRates is a port the adapter implements", () => {
  const rates: ExchangeRates = new FxApiRates(new FxApiClient());
  assert.equal(typeof rates.toEuro, "function");
  assert.ok(scan("shop").has("shop/domain/exchangeRates.ts"));
});

test("converts with the rates it is given", () => {
  const rates = fixedRate(1_500_000);
  assert.equal(new PriceConverter(rates).toEuroCents(1000, "CHF"), 1500);
  assert.deepEqual(rates.asked, ["CHF"]);
});

test("rounds half to even, to whole cents", () => {
  const converter = new PriceConverter(fixedRate(170_000));
  assert.equal(converter.toEuroCents(250, "BRL"), 42);
  assert.equal(converter.toEuroCents(150, "BRL"), 26);
});

test("euro is never looked up", () => {
  const rates = fixedRate(2_000_000);
  assert.equal(new PriceConverter(rates).toEuroCents(999, "EUR"), 999);
  assert.deepEqual(rates.asked, []);
});

test("the adapter asks the client for the pair to euro", () => {
  const rates = new FxApiRates(new FxApiClient());
  assert.equal(rates.toEuro("GBP"), 1_170_000);
  assert.throws(() => rates.toEuro("JPY"), RangeError);
});

test("placing an order stores the row and returns euros", () => {
  const table = new OrderTable();
  const useCase = new PlaceOrder(table, new PriceConverter(fixedRate(2_000_000)));
  const order = newOrder("o-7", "USD", [
    { sku: "pen", quantity: 3, unitPriceCents: 150 },
    { sku: "ink", quantity: 1, unitPriceCents: 400 },
  ]);
  assert.equal(useCase.place(order), 1700);
  assert.deepEqual(table.all(), [{ id: "o-7", lineCount: 2, totalEuroCents: 1700 }]);
});

test("the app wires the real client", () => {
  const table = new OrderTable();
  const order = newOrder("o-8", "GBP", [{ sku: "map", quantity: 1, unitPriceCents: 1000 }]);
  assert.equal(placeOrder(table).place(order), 1170);
  assert.equal(table.find("o-8")?.totalEuroCents, 1170);
});

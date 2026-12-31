import assert from "node:assert/strict";
import { test } from "node:test";
import { readFileSync } from "node:fs";
import { scan } from "./gradingGraph.ts";
import { violations } from "../fitness/architectureRules.ts";
import type { ImportGraph } from "./gradingGraph.ts";

const SHOP = scan("shop");
const ENGINES = ["legacy/", "shop/pricing/legacy", "shop/pricing/modern"];

/** What a file of the real shop imports from these parts. */
function uses(file: string, forbidden: string[]): string[] {
  const used = SHOP.get(file);
  assert.ok(used, `the shop has no file ${file}`);
  return [...used].filter((target) => forbidden.some((part) => target.startsWith(part)));
}

function graphOf(files: Record<string, string[]>): ImportGraph {
  return new Map(Object.entries(files).map(([file, imports]) => [file, new Set(imports)]));
}

test("the checkout knows only the pricing port", () => {
  assert.deepEqual(uses("shop/checkout.ts", [...ENGINES, "shop/pricing/strangler"]), []);
  assert.deepEqual(uses("shop/checkout.ts", ["shop/pricing/api.ts"]), ["shop/pricing/api.ts"]);
});

test("the modern pricing knows neither the legacy nor the strangler", () => {
  const forbidden = ["legacy/", "shop/pricing/legacy", "shop/pricing/strangler"];
  assert.deepEqual(uses("shop/pricing/modern.ts", forbidden), []);
});

test("the strangler and the port do not know the engines", () => {
  assert.deepEqual(uses("shop/pricing/strangler.ts", ENGINES), []);
  assert.deepEqual(uses("shop/pricing/api.ts", ENGINES), []);
});

test("the legacy rule allows only the adapter and the root", () => {
  const graph = graphOf({
    "shop/reports/monthly.ts": ["legacy/priceEngine.ts", "legacy/codes.ts"],
    "shop/pricing/legacy.ts": ["legacy/priceEngine.ts", "node:util"],
    "shop/pricing/legacy/codes.ts": ["legacy/codes.ts"],
    "shop/pricing/legacyTools.ts": ["legacy/priceEngine.ts"],
    "shop/app.ts": ["legacy/priceEngine.ts"],
    "shop/app/main.ts": ["legacy/priceEngine.ts"],
    "shop/cart.ts": ["legacyReports/monthly.ts"],
  });
  assert.deepEqual(violations(graph), [
    "legacy: shop/app/main.ts -> legacy/priceEngine.ts",
    "legacy: shop/pricing/legacyTools.ts -> legacy/priceEngine.ts",
    "legacy: shop/reports/monthly.ts -> legacy/codes.ts",
    "legacy: shop/reports/monthly.ts -> legacy/priceEngine.ts",
  ]);
});

test("the modern rule keeps the new code clean", () => {
  const graph = graphOf({
    "shop/pricing/modern/rules.ts": ["shop/pricing/strangler.ts"],
    "shop/pricing/modern.ts": ["shop/pricing/legacy.ts", "shop/pricing/api.ts"],
    "shop/pricing/strangler.ts": ["shop/pricing/api.ts"],
  });
  assert.deepEqual(violations(graph), [
    "modern: shop/pricing/modern.ts -> shop/pricing/legacy.ts",
    "modern: shop/pricing/modern/rules.ts -> shop/pricing/strangler.ts",
  ]);
});

test("the api rule keeps callers on the port", () => {
  const graph = graphOf({
    "shop/orders/basket.ts": ["shop/pricing/strangler.ts"],
    "shop/checkout.ts": ["shop/pricing/api.ts", "shop/pricing/modern.ts"],
    "shop/pricing/strangler.ts": ["shop/pricing/api.ts"],
    "shop/app.ts": ["shop/pricing/modern.ts"],
  });
  assert.deepEqual(violations(graph), [
    "api: shop/checkout.ts -> shop/pricing/modern.ts",
    "api: shop/orders/basket.ts -> shop/pricing/strangler.ts",
  ]);
});

test("a clean graph has no violations", () => {
  assert.deepEqual(violations(graphOf({ "shop/checkout.ts": ["shop/pricing/api.ts", "node:fs"] })), []);
});

test("the baseline matches the shop exactly", () => {
  const text = readFileSync(new URL("../fitness-baseline.txt", import.meta.url), "utf8");
  const baseline = text.split(/\r?\n/).filter((line) => line.trim() !== "");
  assert.deepEqual(baseline, ["legacy: shop/reports.ts -> legacy/priceEngine.ts"]);
  assert.deepEqual(violations(SHOP), baseline);
});

import assert from "node:assert/strict";
import { mock, test } from "node:test";
import { render, screen, within } from "@testing-library/react";
import { Menu, Price, type Dish } from "../Menu.tsx";

const DISHES: readonly Dish[] = Object.freeze([
  { id: 3, name: "Soup", cents: 450, vegan: true },
  { id: 1, name: "Omelette", cents: 700 },
  { id: 2, name: "Water", cents: 0, vegan: false },
]);

test("nothing to pay is free", () => {
  render(<Price cents={0} />);
  assert.equal(screen.getByText("free").className, "price");
});

test("the menu has a name and a heading", () => {
  render(<Menu title="Lunch" dishes={DISHES} />);
  const section = screen.getByRole("region", { name: "Lunch" });
  assert.equal(within(section).getByRole("heading", { level: 2 }).textContent, "Lunch");
});

test("the dishes keep their order, each with its price", () => {
  render(<Menu title="Lunch" dishes={DISHES} />);
  const items = screen.getAllByRole("listitem");
  assert.deepEqual(items.map((item) => item.querySelector("strong")?.textContent), ["Soup", "Omelette", "Water"]);
  assert.deepEqual(items.map((item) => item.querySelector(".price")?.textContent), ["$4.50", "$7.00", "free"]);
});

test("only vegan dishes say so", () => {
  render(<Menu title="Lunch" dishes={DISHES} />);
  const items = screen.getAllByRole("listitem");
  assert.deepEqual(items.map((item) => item.querySelector("em")?.textContent ?? null), ["vegan", null, null]);
});

test("a closed kitchen shows a sentence and nothing else", () => {
  render(<Menu title="Dinner" dishes={[]} />);
  assert.equal(screen.queryByRole("list"), null);
  assert.equal(screen.getByRole("region").textContent, "DinnerThe kitchen is closed");
});

test("every item has a stable key", () => {
  const complain = mock.method(console, "error", () => {});
  render(<Menu title="Twice" dishes={[{ id: 1, name: "Soup", cents: 1 }, { id: 2, name: "Soup", cents: 1 }]} />);
  const messages = complain.mock.calls.map((call) => String(call.arguments[0]));
  complain.mock.restore();
  assert.deepEqual(messages, []);
});

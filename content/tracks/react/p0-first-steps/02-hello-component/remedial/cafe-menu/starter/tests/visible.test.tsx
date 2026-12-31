import assert from "node:assert/strict";
import { test } from "node:test";
import { render, screen } from "@testing-library/react";
import { Price } from "../Menu.tsx";

test("a price has two decimals", () => {
  render(<Price cents={450} />);
  assert.equal(screen.getByText("$4.50").className, "price");
});

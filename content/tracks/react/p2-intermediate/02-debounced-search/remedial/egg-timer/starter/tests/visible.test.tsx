import assert from "node:assert/strict";
import { test } from "node:test";
import { act, fireEvent, render, screen } from "@testing-library/react";
import { EggTimer } from "../EggTimer.tsx";

test("counts down after Start", (t) => {
  t.mock.timers.enable({ apis: ["setInterval"] });
  render(<EggTimer seconds={180} />);
  assert.equal(screen.getByRole("timer").textContent, "3:00");
  fireEvent.click(screen.getByRole("button", { name: "Start" }));
  act(() => t.mock.timers.tick(1000));
  assert.equal(screen.getByRole("timer").textContent, "2:59");
});

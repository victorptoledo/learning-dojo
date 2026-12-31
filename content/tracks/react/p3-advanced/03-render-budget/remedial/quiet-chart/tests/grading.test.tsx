import assert from "node:assert/strict";
import { beforeEach, test } from "node:test";
import { render, screen } from "@testing-library/react";
import { userEvent } from "@testing-library/user-event";
import { counts, resetCounts } from "../measure.ts";
import { ReportPage, type Sale } from "../ReportPage.tsx";

const SALES: readonly Sale[] = [
  { id: 1, year: 2025, amount: 10 },
  { id: 2, year: 2026, amount: 20 },
  { id: 3, year: 2026, amount: 30 },
];

const chart = () => screen.getByRole("figure", { name: "Sales" });
const tick = () => userEvent.click(screen.getByLabelText("Only 2026"));

beforeEach(resetCounts);

test("the page shows a title, the bars and their total", async () => {
  render(<ReportPage sales={SALES} />);
  assert.equal(screen.getByRole("heading").textContent, "Untitled report");
  assert.equal(chart().textContent, "102030Total: 60");
  await tick();
  assert.equal(chart().textContent, "2030Total: 50");
  await tick();
  assert.equal(chart().textContent, "102030Total: 60");
});

test("the first render draws the chart once", () => {
  render(<ReportPage sales={SALES} />);
  assert.deepEqual(counts, { chart: 1, total: 1 });
});

test("the filter draws it once more", async () => {
  render(<ReportPage sales={SALES} />);
  resetCounts();
  await tick();
  assert.deepEqual(counts, { chart: 1, total: 1 });
});

test("typing costs nothing while the filter is on", async () => {
  render(<ReportPage sales={SALES} />);
  await tick();
  resetCounts();
  await userEvent.type(screen.getByLabelText("Title"), "Quarter 3");
  assert.equal(screen.getByRole("heading").textContent, "Quarter 3");
  assert.deepEqual(counts, { chart: 0, total: 0 });
  assert.equal(chart().textContent, "2030Total: 50");
});

test("new sales are shown, and drawn once", async () => {
  const { rerender } = render(<ReportPage sales={SALES} />);
  await userEvent.type(screen.getByLabelText("Title"), "Q3");
  resetCounts();
  rerender(<ReportPage sales={[...SALES, { id: 4, year: 2026, amount: 40 }]} />);
  assert.equal(chart().textContent, "10203040Total: 100");
  assert.deepEqual(counts, { chart: 1, total: 1 });
  assert.equal(screen.getByRole("heading").textContent, "Q3");
});

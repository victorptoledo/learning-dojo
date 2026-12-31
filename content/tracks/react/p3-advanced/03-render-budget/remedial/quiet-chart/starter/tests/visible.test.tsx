import assert from "node:assert/strict";
import { test } from "node:test";
import { render, screen } from "@testing-library/react";
import { userEvent } from "@testing-library/user-event";
import { counts, resetCounts } from "../measure.ts";
import { ReportPage } from "../ReportPage.tsx";

test("typing a title does not render the chart", async () => {
  render(<ReportPage sales={[{ id: 1, year: 2026, amount: 10 }]} />);
  resetCounts();
  await userEvent.type(screen.getByLabelText("Title"), "May");
  assert.equal(screen.getByRole("heading").textContent, "May");
  assert.deepEqual(counts, { chart: 0, total: 0 });
});

import assert from "node:assert/strict";
import { test } from "node:test";
import { render, screen } from "@testing-library/react";
import { Toast } from "../Toast.tsx";

test("renders outside the app", () => {
  const { container } = render(<Toast message="Saved" onClose={() => {}} />);
  const toast = screen.getByRole("status");
  assert.equal(toast.querySelector("span")?.textContent, "Saved");
  assert.equal(container.contains(toast), false);
});

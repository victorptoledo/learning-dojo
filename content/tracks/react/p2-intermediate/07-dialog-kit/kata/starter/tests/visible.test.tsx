import assert from "node:assert/strict";
import { test } from "node:test";
import { render, screen } from "@testing-library/react";
import { Modal } from "../Modal.tsx";
import { cx } from "../cx.ts";

test("an open modal is a dialog named by its title", () => {
  render(<Modal open title="Settings" onClose={() => {}} />);
  assert.ok(screen.getByRole("dialog", { name: "Settings" }));
});

test("cx keeps the truthy keys of an object", () => {
  assert.equal(cx("btn", { active: true, hidden: false }), "btn active");
});

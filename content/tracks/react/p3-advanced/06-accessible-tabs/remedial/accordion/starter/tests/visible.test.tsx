import assert from "node:assert/strict";
import { test } from "node:test";
import { render, screen } from "@testing-library/react";
import { userEvent } from "@testing-library/user-event";
import { Accordion } from "../Accordion.tsx";

test("a click opens the answer", async () => {
  render(<Accordion items={[{ id: "ship", question: "Do you ship abroad?", answer: <p>Yes.</p> }]} />);
  assert.equal(screen.queryByRole("region"), null);
  await userEvent.click(screen.getByRole("button", { name: "Do you ship abroad?" }));
  assert.equal(screen.getByRole("region", { name: "Do you ship abroad?" }).textContent, "Yes.");
});

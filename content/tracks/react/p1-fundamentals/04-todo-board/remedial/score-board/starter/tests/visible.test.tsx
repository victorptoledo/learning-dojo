import assert from "node:assert/strict";
import { test } from "node:test";
import { render, screen } from "@testing-library/react";
import { userEvent } from "@testing-library/user-event";
import { ScoreBoard } from "../ScoreBoard.tsx";

test("a click gives one point", async () => {
  render(<ScoreBoard players={["Ana", "Ben"]} target={3} />);
  await userEvent.click(screen.getByRole("button", { name: "Point for Ana" }));
  assert.ok(screen.getByText("Ana: 1"));
  assert.ok(screen.getByText("Ben: 0"));
});

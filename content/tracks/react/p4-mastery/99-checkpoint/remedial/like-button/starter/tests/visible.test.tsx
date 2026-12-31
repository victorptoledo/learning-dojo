import assert from "node:assert/strict";
import { test } from "node:test";
import { act, fireEvent, render, screen } from "@testing-library/react";
import { LikeButton } from "../LikeButton.tsx";

test("the like shows before the server answers", async () => {
  render(<LikeButton initial={{ liked: false, count: 7 }} save={() => new Promise(() => {})} />);
  await act(async () => void fireEvent.click(screen.getByRole("button")));
  assert.equal(screen.getByRole("button").textContent, "Like (8)");
  assert.equal(screen.getByRole("button").getAttribute("aria-pressed"), "true");
});

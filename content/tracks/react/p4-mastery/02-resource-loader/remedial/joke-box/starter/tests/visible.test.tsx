import assert from "node:assert/strict";
import { test } from "node:test";
import { act, render, screen } from "@testing-library/react";
import { Joke } from "../JokeBox.tsx";

test("shows the text of the promise", async () => {
  await act(async () => {
    render(<Joke promise={Promise.resolve("A React component walks into a bar.")} />);
  });
  assert.equal(screen.getByText(/walks into a bar/).tagName, "BLOCKQUOTE");
});

import assert from "node:assert/strict";
import { beforeEach, test } from "node:test";
import { act, fireEvent, render, screen } from "@testing-library/react";
import { JokeBox } from "../JokeBox.tsx";

let calls: PromiseWithResolvers<string>[] = [];

const loadJoke = () => {
  const call = Promise.withResolvers<string>();
  calls.push(call);
  return call.promise;
};

const button = () => screen.getByRole<HTMLButtonElement>("button", { name: "Another one" });
const joke = () => document.querySelector("blockquote")?.textContent ?? null;
const answer = (index: number, text: string) => act(async () => calls[index]!.resolve(text));
const click = () => act(async () => void fireEvent.click(button()));

beforeEach(async () => {
  calls = [];
  await act(async () => {
    render(<JokeBox loadJoke={loadJoke} />);
  });
});

test("thinks first and asks only once", async () => {
  assert.equal(screen.getByRole("status").textContent, "Thinking…");
  assert.equal(joke(), null);
  assert.equal(calls.length, 1);
  await answer(0, "one");
  assert.equal(joke(), "one");
  assert.equal(screen.queryByRole("status"), null);
  assert.equal(button().disabled, false);
  assert.equal(calls.length, 1);
});

test("the old joke stays until the new one is here", async () => {
  await answer(0, "one");
  await click();
  assert.equal(calls.length, 2);
  assert.equal(joke(), "one");
  assert.equal(screen.queryByRole("status"), null);
  assert.equal(button().disabled, true);
  await answer(1, "two");
  assert.equal(joke(), "two");
  assert.equal(button().disabled, false);
});

test("works again and again", async () => {
  await answer(0, "one");
  for (const [index, text] of [[1, "two"], [2, "three"]] as const) {
    await click();
    await answer(index, text);
    assert.equal(joke(), text);
  }
  assert.equal(calls.length, 3);
});

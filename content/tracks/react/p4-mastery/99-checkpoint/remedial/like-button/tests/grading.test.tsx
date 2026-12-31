import assert from "node:assert/strict";
import { beforeEach, test } from "node:test";
import { act, fireEvent, render, screen } from "@testing-library/react";
import { LikeButton, type Likes } from "../LikeButton.tsx";

let saves: { liked: boolean; call: PromiseWithResolvers<Likes> }[] = [];

const save = (liked: boolean) => {
  const call = Promise.withResolvers<Likes>();
  saves.push({ liked, call });
  return call.promise;
};

const button = () => screen.getByRole("button");
const shown = () => `${button().textContent} ${button().getAttribute("aria-pressed")}`;
const click = () => act(async () => void fireEvent.click(button()));
const answer = (index: number, likes: Likes) => act(async () => saves[index]!.call.resolve(likes));
const refuse = (index: number) => act(async () => saves[index]!.call.reject(new Error("offline")));

beforeEach(() => {
  saves = [];
});

test("shows the first state without saving", () => {
  render(<LikeButton initial={{ liked: true, count: 3 }} save={save} />);
  assert.equal(shown(), "Like (3) true");
  assert.equal(saves.length, 0);
});

test("the server has the last word", async () => {
  render(<LikeButton initial={{ liked: false, count: 7 }} save={save} />);
  await click();
  assert.equal(shown(), "Like (8) true");
  assert.deepEqual(saves.map((s) => s.liked), [true]);
  await answer(0, { liked: true, count: 12 });
  assert.equal(shown(), "Like (12) true");
});

test("a like can be taken back", async () => {
  render(<LikeButton initial={{ liked: true, count: 3 }} save={save} />);
  await click();
  assert.equal(shown(), "Like (2) false");
  await answer(0, { liked: false, count: 2 });
  assert.equal(shown(), "Like (2) false");
  await click();
  assert.deepEqual(saves.map((s) => s.liked), [false, true]);
  assert.equal(shown(), "Like (3) true");
  await answer(1, { liked: true, count: 3 });
});

test("a failure brings back the last real state and says so", async () => {
  render(<LikeButton initial={{ liked: false, count: 7 }} save={save} />);
  await click();
  await refuse(0);
  assert.equal(shown(), "Like (7) false");
  assert.equal(screen.getByRole("alert").textContent, "Could not save your like");
});

test("the next click removes the message", async () => {
  render(<LikeButton initial={{ liked: false, count: 7 }} save={save} />);
  await click();
  await refuse(0);
  await click();
  assert.equal(screen.queryByRole("alert"), null);
  await answer(1, { liked: true, count: 8 });
  assert.equal(shown(), "Like (8) true");
  assert.equal(screen.queryByRole("alert"), null);
});

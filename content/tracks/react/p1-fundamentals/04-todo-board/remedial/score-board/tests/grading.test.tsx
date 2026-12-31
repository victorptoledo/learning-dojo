import assert from "node:assert/strict";
import { test } from "node:test";
import { fireEvent, render, screen } from "@testing-library/react";
import { userEvent } from "@testing-library/user-event";
import { addPoint, ScoreBoard } from "../ScoreBoard.tsx";

const button = (name: string) => screen.getByRole<HTMLButtonElement>("button", { name });
const status = () => screen.getByRole("status").textContent;

test("addPoint returns a new array", () => {
  const scores = Object.freeze([1, 2, 3]);
  assert.deepEqual(addPoint(scores, 1), [1, 3, 3]);
  assert.deepEqual(scores, [1, 2, 3]);
});

test("starts at zero", () => {
  render(<ScoreBoard players={["Ana", "Ben", "Eva"]} target={5} />);
  assert.equal(screen.getByRole("list", { name: "Scores" }).children.length, 3);
  assert.ok(screen.getByText("Eva: 0"));
  assert.equal(status(), "First to 5 wins");
  assert.equal(button("New game").disabled, true);
});

test("the first to reach the target wins and the buttons stop", async () => {
  render(<ScoreBoard players={["Ana", "Ben"]} target={2} />);
  await userEvent.click(button("Point for Ben"));
  await userEvent.click(button("Point for Ana"));
  assert.equal(status(), "First to 2 wins");
  await userEvent.click(button("Point for Ben"));
  assert.equal(status(), "Ben wins!");
  assert.equal(button("Point for Ana").disabled, true);
  assert.equal(button("Point for Ben").disabled, true);
});

test("a new game starts again from zero", async () => {
  render(<ScoreBoard players={["Ana", "Ben"]} target={1} />);
  await userEvent.click(button("Point for Ana"));
  await userEvent.click(button("New game"));
  assert.ok(screen.getByText("Ana: 0"));
  assert.equal(status(), "First to 1 wins");
  assert.equal(button("New game").disabled, true);
  assert.equal(button("Point for Ana").disabled, false);
});

test("two games do not share their scores", () => {
  render(
    <>
      <ScoreBoard players={["Ana"]} target={3} />
      <ScoreBoard players={["Ben"]} target={3} />
    </>,
  );
  fireEvent.click(button("Point for Ana"));
  assert.ok(screen.getByText("Ben: 0"));
});

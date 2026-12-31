import assert from "node:assert/strict";
import { beforeEach, test } from "node:test";
import { createEvent, fireEvent, render, screen } from "@testing-library/react";
import { userEvent } from "@testing-library/user-event";
import { FeedbackForm, type Feedback } from "../FeedbackForm.tsx";

let sent: Feedback[] = [];
const rating = () => screen.getByLabelText<HTMLSelectElement>("Rating");
const comment = () => screen.getByLabelText<HTMLTextAreaElement>("Comment");
const send = () => userEvent.click(screen.getByRole("button", { name: "Send" }));
const alert = () => screen.queryByRole("alert")?.textContent ?? null;

beforeEach(() => {
  sent = [];
});

const show = () => render(<FeedbackForm onSend={(feedback) => sent.push(feedback)} />);

test("starts empty, with no message", () => {
  show();
  assert.equal(rating().value, "");
  assert.deepEqual(Array.from(rating().options, (option) => option.text), ["Choose…", "Good", "Bad"]);
  assert.ok(screen.getByText("0 of 100 characters"));
  assert.equal(alert(), null);
});

test("the counter follows the comment", async () => {
  show();
  await userEvent.type(comment(), "nice");
  assert.ok(screen.getByText("4 of 100 characters"));
});

test("a rating is required", async () => {
  show();
  await send();
  assert.equal(alert(), "Choose a rating");
  assert.deepEqual(sent, []);
});

test("a bad rating needs a comment", async () => {
  show();
  await userEvent.selectOptions(rating(), "bad");
  await userEvent.type(comment(), "  ");
  await send();
  assert.equal(alert(), "Tell us what went wrong");
  await userEvent.type(comment(), "too slow ");
  await send();
  assert.deepEqual(sent, [{ rating: "bad", comment: "too slow" }]);
  assert.equal(alert(), null);
  assert.equal(screen.queryByRole("button"), null);
});

test("100 characters fit and 101 do not", async () => {
  show();
  await userEvent.selectOptions(rating(), "good");
  fireEvent.change(comment(), { target: { value: "x".repeat(101) } });
  await send();
  assert.equal(alert(), "Keep it under 100 characters");
  fireEvent.change(comment(), { target: { value: "x".repeat(100) } });
  await send();
  assert.equal(sent.length, 1);
});

test("the page does not reload", () => {
  show();
  const form = rating().form!;
  const event = createEvent.submit(form);
  fireEvent(form, event);
  assert.equal(event.defaultPrevented, true);
});

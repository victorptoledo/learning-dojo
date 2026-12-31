import assert from "node:assert/strict";
import { test } from "node:test";
import { render, screen } from "@testing-library/react";
import { userEvent } from "@testing-library/user-event";
import { Accordion, type AccordionItem } from "../Accordion.tsx";

const ITEMS: readonly AccordionItem[] = ["One", "Two", "Three"].map((name) => ({
  id: name.toLowerCase(),
  question: `${name}?`,
  answer: `Answer ${name}`,
}));

const question = (name: string) => screen.getByRole("button", { name: `${name}?` });
const expanded = () => screen.getAllByRole("button").map((button) => button.getAttribute("aria-expanded"));
const visible = () => screen.queryAllByRole("region").map((region) => region.textContent);

test("starts closed, with a heading for each question", () => {
  render(<Accordion items={ITEMS} />);
  assert.deepEqual(expanded(), ["false", "false", "false"]);
  assert.deepEqual(visible(), []);
  assert.deepEqual(screen.getAllByRole("heading", { level: 3 }).map((h) => h.textContent), ["One?", "Two?", "Three?"]);
});

test("several answers can be open, and a second click closes one", async () => {
  render(<Accordion items={ITEMS} />);
  await userEvent.click(question("One"));
  await userEvent.click(question("Three"));
  assert.deepEqual(expanded(), ["true", "false", "true"]);
  assert.deepEqual(visible(), ["Answer One", "Answer Three"]);
  await userEvent.click(question("One"));
  assert.deepEqual(visible(), ["Answer Three"]);
});

test("every button points at its answer, also while it is closed", () => {
  render(<Accordion items={ITEMS} />);
  for (const item of ITEMS) {
    const button = screen.getByRole("button", { name: item.question });
    const answer = document.getElementById(button.getAttribute("aria-controls") ?? "");
    assert.equal(answer?.textContent, item.answer);
    assert.equal(answer?.hidden, true);
    assert.equal(answer?.getAttribute("aria-labelledby"), button.id);
  }
});

test("the arrows move the focus and wrap around", async () => {
  render(<Accordion items={ITEMS} />);
  question("One").focus();
  await userEvent.keyboard("{ArrowDown}");
  assert.equal(document.activeElement, question("Two"));
  await userEvent.keyboard("{ArrowDown}{ArrowDown}");
  assert.equal(document.activeElement, question("One"));
  await userEvent.keyboard("{ArrowUp}");
  assert.equal(document.activeElement, question("Three"));
  assert.deepEqual(visible(), []);
});

test("Enter and Space open the answer", async () => {
  render(<Accordion items={ITEMS} />);
  question("Two").focus();
  await userEvent.keyboard("{Enter}");
  assert.deepEqual(visible(), ["Answer Two"]);
  await userEvent.keyboard(" ");
  assert.deepEqual(visible(), []);
});

test("ids are unique with two accordions on the page", () => {
  render(
    <>
      <Accordion items={ITEMS} />
      <Accordion items={ITEMS} />
    </>,
  );
  const ids = Array.from(document.querySelectorAll("[id]"), (element) => element.id);
  assert.equal(ids.length, 12);
  assert.equal(new Set(ids).size, 12);
});

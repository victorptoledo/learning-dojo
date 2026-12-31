import assert from "node:assert/strict";
import { mock, test, type TestContext } from "node:test";
import { act, fireEvent, render, screen } from "@testing-library/react";
import { Toast } from "../Toast.tsx";

function clock(t: TestContext) {
  t.mock.timers.enable({ apis: ["setTimeout"] });
  return (ms: number) => act(() => t.mock.timers.tick(ms));
}

test("no message, no toast", (t) => {
  const pass = clock(t);
  const close = mock.fn();
  render(<Toast message={null} onClose={close} />);
  assert.equal(screen.queryByRole("status"), null);
  pass(10_000);
  assert.equal(close.mock.callCount(), 0);
});

test("closes once after four seconds", (t) => {
  const pass = clock(t);
  const close = mock.fn();
  render(<Toast message="Saved" onClose={close} />);
  pass(3999);
  assert.equal(close.mock.callCount(), 0);
  pass(1);
  assert.equal(close.mock.callCount(), 1);
  pass(10_000);
  assert.equal(close.mock.callCount(), 1);
});

test("a parent that renders again does not extend the time", (t) => {
  const pass = clock(t);
  const old = mock.fn();
  const close = mock.fn();
  const { rerender } = render(<Toast message="Saved" onClose={() => old()} durationMs={100} />);
  pass(60);
  rerender(<Toast message="Saved" onClose={() => close()} durationMs={100} />);
  pass(40);
  assert.equal(close.mock.callCount(), 1, "the latest onClose is called");
  assert.equal(old.mock.callCount(), 0);
});

test("a new message starts the time again", (t) => {
  const pass = clock(t);
  const close = mock.fn();
  const { rerender } = render(<Toast message="Saved" onClose={close} durationMs={100} />);
  pass(60);
  rerender(<Toast message="Deleted" onClose={close} durationMs={100} />);
  pass(60);
  assert.equal(close.mock.callCount(), 0);
  pass(40);
  assert.equal(close.mock.callCount(), 1);
});

test("the mouse holds the toast", (t) => {
  const pass = clock(t);
  const close = mock.fn();
  render(<Toast message="Saved" onClose={close} durationMs={100} />);
  pass(60);
  fireEvent.mouseEnter(screen.getByRole("status"));
  pass(5000);
  assert.equal(close.mock.callCount(), 0);
  fireEvent.mouseLeave(screen.getByRole("status"));
  pass(99);
  assert.equal(close.mock.callCount(), 0);
  pass(1);
  assert.equal(close.mock.callCount(), 1);
});

test("the button closes it, and the focus stays where it was", () => {
  const close = mock.fn();
  const view = (message: string | null) => (
    <>
      <input aria-label="Name" />
      <Toast message={message} onClose={close} />
    </>
  );
  const { rerender } = render(view(null));
  screen.getByLabelText("Name").focus();
  rerender(view("Saved"));
  assert.equal(document.activeElement, screen.getByLabelText("Name"));
  fireEvent.click(screen.getByRole("button", { name: "Close" }));
  assert.equal(close.mock.callCount(), 1);
});

test("leaves no timer behind when the page goes away", (t) => {
  const pass = clock(t);
  const close = mock.fn();
  const { unmount } = render(<Toast message="Saved" onClose={close} />);
  unmount();
  pass(10_000);
  assert.equal(close.mock.callCount(), 0);
});

import assert from "node:assert/strict";
import { describe, mock, test, type TestContext } from "node:test";
import { act, fireEvent, render, screen } from "@testing-library/react";
import { EggTimer } from "../EggTimer.tsx";
import { useInterval } from "../useInterval.ts";

function clock(t: TestContext) {
  t.mock.timers.enable({ apis: ["setInterval"] });
  return (ms: number) => act(() => t.mock.timers.tick(ms));
}

function Probe({ onTick, delay }: { onTick: () => void; delay: number | null }) {
  useInterval(() => onTick(), delay);
  return null;
}

describe("useInterval", () => {
  test("calls the latest callback without restarting", (t) => {
    const pass = clock(t);
    const first = mock.fn();
    const second = mock.fn();
    const { rerender } = render(<Probe onTick={first} delay={100} />);
    pass(60);
    rerender(<Probe onTick={second} delay={100} />);
    pass(40);
    assert.equal(first.mock.callCount(), 0);
    assert.equal(second.mock.callCount(), 1);
  });

  test("null pauses it, and a new delay starts it again", (t) => {
    const pass = clock(t);
    const tick = mock.fn();
    const { rerender } = render(<Probe onTick={tick} delay={null} />);
    pass(1000);
    assert.equal(tick.mock.callCount(), 0);
    rerender(<Probe onTick={tick} delay={10} />);
    pass(30);
    assert.equal(tick.mock.callCount(), 3);
    rerender(<Probe onTick={tick} delay={null} />);
    pass(1000);
    assert.equal(tick.mock.callCount(), 3);
  });

  test("stops on unmount", (t) => {
    const pass = clock(t);
    const tick = mock.fn();
    const { unmount } = render(<Probe onTick={tick} delay={10} />);
    unmount();
    pass(1000);
    assert.equal(tick.mock.callCount(), 0);
  });
});

describe("EggTimer", () => {
  const shown = () => screen.getByRole("timer").textContent;
  const press = (name: string) => fireEvent.click(screen.getByRole("button", { name }));

  test("waits for Start, and can pause and go on", (t) => {
    const pass = clock(t);
    render(<EggTimer seconds={65} />);
    pass(5000);
    assert.equal(shown(), "1:05");
    press("Start");
    pass(6000);
    assert.equal(shown(), "0:59");
    press("Pause");
    pass(5000);
    assert.equal(shown(), "0:59");
    press("Go on");
    pass(1000);
    assert.equal(shown(), "0:58");
  });

  test("ends at zero", (t) => {
    const pass = clock(t);
    render(<EggTimer seconds={2} />);
    press("Start");
    pass(1000);
    assert.equal(screen.queryByRole("alert"), null);
    pass(1000);
    assert.equal(shown(), "0:00");
    assert.equal(screen.getByRole("alert").textContent, "Your egg is ready");
    assert.equal(screen.queryByRole("button"), null);
    pass(5000);
    assert.equal(shown(), "0:00");
  });
});

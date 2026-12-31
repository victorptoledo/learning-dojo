import assert from "node:assert/strict";
import { beforeEach, describe, test } from "node:test";
import { act, render, screen } from "@testing-library/react";
import { userEvent } from "@testing-library/user-event";
import { renderToString } from "react-dom/server";
import { Navigation } from "../Navigation.tsx";
import { useMediaQuery } from "../useMediaQuery.ts";
import { installScreen, listenerCount, resize, subscriptions } from "./screen-size.ts";

const LINKS = [
  { href: "/shop", text: "Shop" },
  { href: "/help", text: "Help" },
];

function Probe({ query = "(max-width: 600px)" }: { query?: string }) {
  return <p>{String(useMediaQuery(query))}</p>;
}

beforeEach(() => installScreen(1000));

describe("useMediaQuery", () => {
  test("subscribes once, however often the component renders", () => {
    const { rerender } = render(<Probe />);
    rerender(<Probe />);
    rerender(<Probe />);
    assert.equal(subscriptions, 1);
  });

  test("a new query changes the answer and the subscription", () => {
    const { rerender } = render(<Probe />);
    rerender(<Probe query="(max-width: 1200px)" />);
    assert.ok(screen.getByText("true"));
    assert.equal(listenerCount(), 1);
  });

  test("leaves no listener behind", () => {
    const { unmount } = render(<Probe />);
    assert.equal(listenerCount(), 1);
    unmount();
    assert.equal(listenerCount(), 0);
  });

  test("is false on a server", () => {
    installScreen(300);
    assert.equal(renderToString(<Probe />), "<p>false</p>");
  });
});

describe("Navigation", () => {
  const menu = () => screen.queryByRole("button", { name: "Menu" });
  const links = () => screen.queryAllByRole("link").map((a) => a.getAttribute("href"));

  test("shows the links on a wide screen", () => {
    render(<Navigation links={LINKS} />);
    assert.ok(screen.getByRole("navigation", { name: "Main" }));
    assert.deepEqual(links(), ["/shop", "/help"]);
    assert.equal(menu(), null);
  });

  test("hides them behind a menu on a narrow one", async () => {
    installScreen(400);
    render(<Navigation links={LINKS} />);
    assert.deepEqual(links(), []);
    assert.equal(menu()?.getAttribute("aria-expanded"), "false");
    await userEvent.click(menu()!);
    assert.equal(menu()?.getAttribute("aria-expanded"), "true");
    assert.deepEqual(links(), ["/shop", "/help"]);
    await userEvent.click(menu()!);
    assert.deepEqual(links(), []);
  });

  test("an open menu is closed after the window was wide", async () => {
    installScreen(400);
    render(<Navigation links={LINKS} />);
    await userEvent.click(menu()!);
    act(() => resize(1000));
    assert.equal(menu(), null);
    assert.deepEqual(links(), ["/shop", "/help"]);
    act(() => resize(400));
    assert.deepEqual(links(), []);
  });
});

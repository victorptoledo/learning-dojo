import assert from "node:assert/strict";
import { describe, test } from "node:test";
import { useState } from "react";
import { fireEvent, render, screen } from "@testing-library/react";
import { userEvent } from "@testing-library/user-event";
import { Modal } from "../Modal.tsx";
import { withLoading } from "../withLoading.tsx";
import { cx } from "../cx.ts";

function Page({ onClose = () => {} }: { onClose?: () => void }) {
  const [open, setOpen] = useState(false);
  return (
    <div data-app="">
      <button onClick={() => setOpen(true)}>Delete</button>
      <Modal
        open={open}
        title="Delete file?"
        onClose={() => {
          onClose();
          setOpen(false);
        }}
      >
        <p>This cannot be undone.</p>
        <button>Confirm</button>
      </Modal>
    </div>
  );
}

describe("Modal", () => {
  test("renders nothing while closed", () => {
    render(<Page />);
    assert.equal(screen.queryByRole("dialog"), null);
  });

  test("is a modal dialog named by its title, portalled out of the app", async () => {
    render(<Page />);
    await userEvent.click(screen.getByRole("button", { name: "Delete" }));
    const dialog = screen.getByRole("dialog", { name: "Delete file?" });
    assert.equal(dialog.getAttribute("aria-modal"), "true");
    assert.equal(dialog.closest("[data-app]"), null, "the dialog must be rendered through a portal, outside the app's DOM");
    assert.ok(document.body.contains(dialog));
  });

  test("renders into a given container", () => {
    const host = document.createElement("section");
    document.body.append(host);
    try {
      render(<Modal open title="Hi" onClose={() => {}} container={host} />);
      assert.ok(host.querySelector('[role="dialog"]'), "the dialog should be inside the container");
    } finally {
      host.remove();
    }
  });

  test("moves focus into the dialog and back to the trigger", async () => {
    render(<Page />);
    const trigger = screen.getByRole("button", { name: "Delete" });
    await userEvent.click(trigger);
    const dialog = screen.getByRole("dialog");
    assert.ok(dialog.contains(document.activeElement), "focus should move into the dialog when it opens");
    await userEvent.keyboard("{Escape}");
    assert.equal(screen.queryByRole("dialog"), null);
    assert.equal(document.activeElement, trigger, "focus should return to the element that had it");
  });

  test("Escape closes it once, and only while open", async () => {
    let closes = 0;
    render(<Page onClose={() => closes++} />);
    await userEvent.keyboard("{Escape}");
    assert.equal(closes, 0);
    await userEvent.click(screen.getByRole("button", { name: "Delete" }));
    await userEvent.keyboard("{Escape}");
    assert.equal(closes, 1);
    await userEvent.keyboard("{Escape}");
    assert.equal(closes, 1, "the keydown listener must be removed when the dialog closes");
  });

  test("a click on the backdrop closes it, a click inside does not", async () => {
    let closes = 0;
    render(<Page onClose={() => closes++} />);
    await userEvent.click(screen.getByRole("button", { name: "Delete" }));
    await userEvent.click(screen.getByRole("button", { name: "Confirm" }));
    fireEvent.click(screen.getByText("This cannot be undone."));
    assert.equal(closes, 0, "clicks inside the dialog must not close it");
    fireEvent.click(screen.getByTestId("backdrop"));
    assert.equal(closes, 1);
  });

  test("unmounting removes the listener", async () => {
    let closes = 0;
    const { unmount } = render(<Modal open title="Hi" onClose={() => closes++} />);
    unmount();
    await userEvent.keyboard("{Escape}");
    assert.equal(closes, 0);
  });
});

describe("withLoading", () => {
  function Greeting(props: { name: string }) {
    return <p>Hello, {props.name}. Props: {Object.keys(props).sort().join(",")}</p>;
  }
  const LoadingGreeting = withLoading(Greeting);

  test("shows a status while loading", () => {
    render(<LoadingGreeting name="Ana" loading />);
    assert.equal(screen.getByRole("status").textContent, "Loading…");
    assert.equal(screen.queryByText(/Hello/), null);
  });

  test("renders the component with its own props, without loading", () => {
    render(<LoadingGreeting name="Ana" loading={false} />);
    assert.equal(screen.getByText(/Hello/).textContent, "Hello, Ana. Props: name");
    assert.equal(screen.queryByRole("status"), null);
  });

  test("names itself after the wrapped component", () => {
    assert.equal(LoadingGreeting.displayName, "withLoading(Greeting)");
    assert.equal(withLoading(() => null).displayName, "withLoading(Component)");
  });

  test("requires loading in its props", () => {
    // @ts-expect-error: loading is required
    const element = <LoadingGreeting name="Ana" />;
    assert.ok(element);
  });
});

describe("cx", () => {
  test("joins strings and skips falsy values", () => {
    assert.equal(cx("btn", false, null, undefined, "", "wide"), "btn wide");
    assert.equal(cx(), "");
  });

  test("objects contribute their truthy keys", () => {
    assert.equal(cx("btn", { "btn--primary": true, "btn--disabled": false, "is-busy": null }), "btn btn--primary");
  });

  test("arrays are flattened", () => {
    assert.equal(cx("a", ["b", ["c", { d: true }], false], []), "a b c d");
  });
});

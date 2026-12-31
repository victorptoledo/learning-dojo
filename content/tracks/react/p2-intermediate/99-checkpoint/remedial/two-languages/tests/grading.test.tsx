import assert from "node:assert/strict";
import { memo, useState } from "react";
import { mock, test } from "node:test";
import { render, screen } from "@testing-library/react";
import { userEvent } from "@testing-library/user-event";
import { LanguageProvider, LanguageSwitch, useLanguage } from "../language.tsx";
import type { TextKey } from "../texts.ts";

function Text({ id, values }: { id: TextKey; values?: Record<string, string | number> }) {
  return <p>{useLanguage().t(id, values)}</p>;
}

test("English is the default", () => {
  render(
    <LanguageProvider>
      <Text id="bye" />
    </LanguageProvider>,
  );
  assert.ok(screen.getByText("Goodbye"));
});

test("fills every gap, also with 0, and leaves unknown ones", () => {
  render(
    <LanguageProvider>
      <Text id="cart" values={{ count: 0, name: "$&" }} />
      <Text id="hello" />
    </LanguageProvider>,
  );
  assert.ok(screen.getByText("0 items for $&"));
  assert.ok(screen.getByText("Hello, {name}!"));
});

test("the switch changes the whole page", async () => {
  render(
    <LanguageProvider>
      <LanguageSwitch />
      <Text id="bye" />
    </LanguageProvider>,
  );
  const pressed = () => screen.getAllByRole("button").map((b) => `${b.textContent} ${b.getAttribute("aria-pressed")}`);
  assert.deepEqual(pressed(), ["English true", "Português false"]);
  await userEvent.click(screen.getByRole("button", { name: "Português" }));
  assert.deepEqual(pressed(), ["English false", "Português true"]);
  assert.ok(screen.getByText("Até logo"));
});

test("without a provider it says what is missing", () => {
  const quiet = mock.method(console, "error", () => {});
  assert.throws(() => render(<Text id="bye" />), /useLanguage must be used inside <LanguageProvider>/);
  quiet.mock.restore();
});

test("a parent that renders again does not render the users of the context", async () => {
  let renders = 0;
  const Counted = memo(function Counted() {
    renders += 1;
    return <p>{useLanguage().t("bye")}</p>;
  });
  function App() {
    const [clicks, setClicks] = useState(0);
    return (
      <>
        <button type="button" onClick={() => setClicks(clicks + 1)}>
          {`clicks ${clicks}`}
        </button>
        <LanguageProvider>
          <Counted />
        </LanguageProvider>
      </>
    );
  }
  render(<App />);
  await userEvent.click(screen.getByRole("button"));
  assert.ok(screen.getByText("clicks 1"));
  assert.equal(renders, 1);
});

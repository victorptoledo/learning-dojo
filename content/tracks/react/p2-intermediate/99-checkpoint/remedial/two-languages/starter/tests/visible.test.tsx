import assert from "node:assert/strict";
import { test } from "node:test";
import { render, screen } from "@testing-library/react";
import { LanguageProvider, useLanguage } from "../language.tsx";

function Hello() {
  return <p>{useLanguage().t("hello", { name: "Ana" })}</p>;
}

test("translates and fills the gaps", () => {
  render(
    <LanguageProvider initial="pt">
      <Hello />
    </LanguageProvider>,
  );
  assert.ok(screen.getByText("Olá, Ana!"));
});

import assert from "node:assert/strict";
import { test } from "node:test";
import { act, render, screen } from "@testing-library/react";
import { useMediaQuery } from "../useMediaQuery.ts";
import { installScreen, resize } from "./screen-size.ts";

function Probe() {
  return <p>{useMediaQuery("(max-width: 600px)") ? "narrow" : "wide"}</p>;
}

test("follows the size of the window", () => {
  installScreen(1000);
  render(<Probe />);
  assert.ok(screen.getByText("wide"));
  act(() => resize(500));
  assert.ok(screen.getByText("narrow"));
});

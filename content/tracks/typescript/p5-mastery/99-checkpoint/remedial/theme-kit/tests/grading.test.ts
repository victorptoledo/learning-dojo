import assert from "node:assert/strict";
import { test } from "node:test";
import { createTheme, defineTheme, parseChoices } from "@dojo/flags";

const theme = defineTheme({ color: ["blue", "red"], density: ["cozy", "compact"] });

test("defineTheme refuses an option without choices", () => {
  assert.throws(() => defineTheme({ color: [] }), RangeError);
  const options = { color: ["blue"] };
  assert.equal(defineTheme(options), options);
});

test("parseChoices accepts any part of the options", () => {
  assert.deepEqual(parseChoices(theme, {}), {});
  assert.deepEqual(parseChoices(theme, { color: "red" }), { color: "red" });
});

test("parseChoices refuses other choices, other keys and other values", () => {
  for (const input of [null, [], "red", { color: "green" }, { color: 1 }, { font: "serif" }]) {
    assert.equal(parseChoices(theme, input), null, JSON.stringify(input));
  }
});

test("a load replaces what was loaded before", async () => {
  const client = createTheme(theme);
  assert.equal(await client.load(async () => ({ color: "red" })), "applied");
  assert.equal(client.get("color"), "red");
  assert.equal(await client.load(async () => ({ density: "compact" })), "applied");
  assert.equal(client.get("color"), "blue");
  assert.equal(client.get("density"), "compact");
});

test("an invalid load changes nothing", async () => {
  const client = createTheme(theme);
  await client.load(async () => ({ color: "red" }));
  assert.equal(await client.load(async () => ({ color: "green" })), "invalid");
  assert.equal(client.get("color"), "red");
});

test("a load that another one overtook is stale", async () => {
  const client = createTheme(theme);
  const slow = Promise.withResolvers<unknown>();
  const first = client.load(() => slow.promise);
  assert.equal(await client.load(async () => ({ color: "red" })), "applied");
  slow.resolve({ density: "compact" });
  assert.equal(await first, "stale");
  assert.equal(client.get("color"), "red");
  assert.equal(client.get("density"), "cozy");
});

test("a failed load rejects with its own error and changes nothing", async () => {
  const client = createTheme(theme);
  await client.load(async () => ({ color: "red" }));
  const error = new Error("offline");
  await assert.rejects(client.load(() => Promise.reject(error)), error);
  assert.equal(client.get("color"), "red");
});

test("internal files are closed at runtime too", async () => {
  const internal = "@dojo/flags/index.ts";
  await assert.rejects(import(internal), { code: "ERR_PACKAGE_PATH_NOT_EXPORTED" });
});

import assert from "node:assert/strict";
import { test } from "node:test";
import { type Handlers, run } from "../robot.ts";
import { checksum } from "../vendor/checksum.js";

const handlers: Handlers = {
  move: (command) => `moved ${command.metres}`,
  turn: (command) => `turned ${command.direction}`,
  say: (command) => `said ${command.text}`,
};

const signed = (text: string) => `${text}#${checksum(text)}`;
const send = (value: unknown) => run(signed(JSON.stringify(value)), handlers);
const rejected = (reason: string) => ({ status: "rejected", reason });

test("each command reaches its handler", () => {
  assert.deepEqual(send({ type: "move", metres: -1.5 }), { status: "done", reply: "moved -1.5" });
  assert.deepEqual(send({ type: "say", text: "hi" }), { status: "done", reply: "said hi" });
});

test("a text may contain the separator", () => {
  assert.deepEqual(send({ type: "say", text: "#1 robot" }), {
    status: "done",
    reply: "said #1 robot",
  });
});

test("a missing or wrong checksum", () => {
  const text = '{"type":"say","text":"hi"}';
  assert.deepEqual(run(text, handlers), rejected("checksum"));
  assert.deepEqual(run(`${text}#${checksum(text) + 1}`, handlers), rejected("checksum"));
});

test("the checksum comes before the JSON", () => {
  assert.deepEqual(run("{oops#1000", handlers), rejected("checksum"));
  assert.deepEqual(run(signed("{oops"), handlers), rejected("json"));
});

test("commands the schema refuses", () => {
  for (const value of [
    null,
    {},
    { type: "jump" },
    { type: "move", metres: 0 },
    { type: "move", metres: "1" },
    { type: "turn", direction: "up" },
    { type: "say", text: "" },
  ]) {
    assert.deepEqual(send(value), rejected("schema"), JSON.stringify(value));
  }
});

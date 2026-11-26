import assert from "node:assert/strict";
import { readdirSync } from "node:fs";
import { test } from "node:test";
import { parseChannel } from "../channel.ts";
import { Dispatcher } from "../dispatcher.ts";
import { code, count, rawSource } from "./support.ts";

const refused = (message: string) => ({ name: "RangeError", message });

// ---- behaviour ------------------------------------------------------------------

test("email is sent at any hour and costs nothing", () => {
  const dispatcher = new Dispatcher();
  for (const hour of [0, 6, 7, 21, 22, 23]) {
    assert.equal(dispatcher.send("email", "ana", `hello ${hour}`, hour), true, `hour ${hour}`);
  }
  assert.equal(dispatcher.sent().length, 6);
  assert.equal(dispatcher.sent()[0], "EMAIL ana: hello 0");
  assert.equal(dispatcher.costCents(), 0);
  assert.deepEqual(dispatcher.held(), []);
});

test("sms is cut at 160 characters and costs five cents", () => {
  const dispatcher = new Dispatcher();
  const exact = "a".repeat(160);
  assert.equal(dispatcher.send("sms", "bo", exact, 12), true);
  assert.equal(dispatcher.send("sms", "bo", "b".repeat(161), 12), true);
  assert.equal(dispatcher.sent()[0], `SMS bo: ${exact}`, "160 characters fit");
  assert.equal(dispatcher.sent()[1], `SMS bo: ${"b".repeat(157)}...`);
  assert.equal(dispatcher.costCents(), 10);
});

test("push keeps the first 40 characters and costs one cent", () => {
  const dispatcher = new Dispatcher();
  assert.equal(dispatcher.send("push", "cy", "p".repeat(45), 9), true);
  assert.equal(dispatcher.send("push", "cy", "short", 9), true);
  assert.deepEqual(dispatcher.sent(), [`PUSH cy: ${"p".repeat(40)}`, "PUSH cy: short"]);
  assert.equal(dispatcher.costCents(), 2);
});

test("quiet hours run from 22 to 7", () => {
  const dispatcher = new Dispatcher();
  assert.equal(dispatcher.send("sms", "d", "at 21", 21), true);
  assert.equal(dispatcher.send("sms", "d", "at 22", 22), false);
  assert.equal(dispatcher.send("push", "d", "at 0", 0), false);
  assert.equal(dispatcher.send("push", "d", "at 6", 6), false);
  assert.equal(dispatcher.send("push", "d", "at 7", 7), true);
  assert.deepEqual(dispatcher.sent(), ["SMS d: at 21", "PUSH d: at 7"]);
  assert.deepEqual(dispatcher.held(), ["SMS d: at 22", "PUSH d: at 0", "PUSH d: at 6"]);
  assert.equal(dispatcher.costCents(), 6, "held messages cost nothing until they are sent");
});

test("held messages go out in order once quiet hours end", () => {
  const dispatcher = new Dispatcher();
  dispatcher.send("push", "e", "first", 23);
  dispatcher.send("sms", "e", "second", 23);
  dispatcher.send("email", "e", "third", 23);
  assert.equal(dispatcher.releaseHeld(23), 0);
  assert.equal(dispatcher.releaseHeld(6), 0);
  assert.deepEqual(dispatcher.held(), ["PUSH e: first", "SMS e: second"]);
  assert.equal(dispatcher.releaseHeld(7), 2);
  assert.deepEqual(dispatcher.sent(), ["EMAIL e: third", "PUSH e: first", "SMS e: second"]);
  assert.deepEqual(dispatcher.held(), []);
  assert.equal(dispatcher.costCents(), 6);
  assert.equal(dispatcher.releaseHeld(12), 0, "nothing left to release");
});

test("bad input is refused with its message", () => {
  const dispatcher = new Dispatcher();
  assert.throws(() => dispatcher.send("fax", "f", "hi", 10), refused("unknown channel: fax"));
  assert.throws(() => dispatcher.send("SMS", "f", "hi", 10), refused("unknown channel: SMS"), "channel names are exact");
  assert.throws(() => dispatcher.send("toString", "f", "hi", 10), refused("unknown channel: toString"));
  assert.throws(() => dispatcher.send("sms", "f", "   ", 10), refused("text is required"));
  assert.throws(() => dispatcher.send("email", "f", null, 10), refused("text is required"));
  assert.throws(() => dispatcher.send("email", "f", "hi", 24), refused("hour must be 0-23"));
  assert.throws(() => dispatcher.send("email", "f", "hi", -1), RangeError);
  assert.throws(() => dispatcher.releaseHeld(24), RangeError);
  assert.deepEqual(dispatcher.sent(), [], "nothing is sent on a refusal");
});

test("the lists handed out are copies", () => {
  const dispatcher = new Dispatcher();
  dispatcher.send("email", "g", "one", 10);
  dispatcher.send("sms", "g", "two", 23);
  dispatcher.sent().length = 0;
  dispatcher.held().length = 0;
  assert.deepEqual(dispatcher.sent(), ["EMAIL g: one"]);
  assert.deepEqual(dispatcher.held(), ["SMS g: two"]);
});

test("each channel owns its rules", () => {
  const [email, sms, push] = [parseChannel("email"), parseChannel("sms"), parseChannel("push")];
  assert.deepEqual([email.costCents(), sms.costCents(), push.costCents()], [0, 5, 1]);
  assert.deepEqual([email.waitsForQuietHours(), sms.waitsForQuietHours(), push.waitsForQuietHours()], [false, true, true]);
  assert.equal(email.format("h", "hi"), "EMAIL h: hi");
  assert.equal(push.format("h", "x".repeat(41)), `PUSH h: ${"x".repeat(40)}`);
  assert.throws(() => parseChannel("pigeon"), refused("unknown channel: pigeon"));
});

// ---- structure ------------------------------------------------------------------

const sources = () =>
  (readdirSync(new URL("..", import.meta.url), { recursive: true }) as string[])
    .map((file) => file.replaceAll("\\", "/"))
    .filter((file) => file.endsWith(".ts") && !file.startsWith("tests/") && !file.startsWith("node_modules/"));

/** Non-blank line counts of the function, method and arrow-function bodies in stripped code. */
function bodyLengths(text: string): number[] {
  const lengths: number[] = [];
  const opener = /\)\s*(?::\s*[^{;=]+?)?\s*\{|=>\s*\{/g;
  let match: RegExpExecArray | null;
  while ((match = opener.exec(text)) !== null) {
    const before = text.slice(Math.max(0, match.index - 200), match.index + 1);
    if (/\b(if|for|while|switch|catch)\s*\([^;{}]*\)$/.test(before)) {
      continue;
    }
    const open = match.index + match[0].length - 1;
    let depth = 0;
    let close = open;
    for (; close < text.length; close++) {
      if (text[close] === "{") depth++;
      if (text[close] === "}" && --depth === 0) break;
    }
    lengths.push(text.slice(open + 1, close).split("\n").filter((line) => line.trim() !== "").length);
    opener.lastIndex = close;
  }
  return lengths;
}

test("structure: channel is a closed union of three classes", () => {
  const channel = code("channel.ts");
  const union = /\btype\s+Channel\s*=\s*\|?\s*(\w+)\s*\|\s*(\w+)\s*\|\s*(\w+)\s*;/.exec(channel);
  assert.ok(union, "channel.ts should declare type Channel = A | B | C, one member per channel");
  for (const member of union.slice(1)) {
    assert.match(channel, new RegExp(`\\bclass\\s+${member}\\b`), `${member} should be a class in channel.ts`);
  }
});

test("structure: the needless indirection is gone", () => {
  for (const file of sources()) {
    const text = code(file);
    assert.doesNotMatch(text, /\b(class|interface|type)\s+\w*(Factory|Provider|Strategy)\b/, `${file}: one closed union of channels replaces the chain`);
    assert.doesNotMatch(text, /\bgetInstance\b/, `${file} still has a singleton`);
    assert.doesNotMatch(text, /\bstatic\s+(?!readonly\b)(?:private\s+|#)?\w+\s*[:=;]/, `${file}: a static field that is not readonly is global mutable state`);
    assert.doesNotMatch(text, /^(export\s+)?(let|var)\s/m, `${file}: a module-level let is global mutable state`);
  }
});

test("structure: each channel name is written once", () => {
  const all = sources().map((file) => rawSource(file)).join("\n");
  for (const channel of ["email", "sms", "push"]) {
    assert.ok(count(all, new RegExp(`["'\`]${channel}["'\`]`)) <= 1, `the literal "${channel}" should appear at most once (where names are parsed)`);
  }
});

test("structure: functions are short and the dispatcher is small", () => {
  for (const file of sources()) {
    const longest = Math.max(0, ...bodyLengths(code(file)));
    assert.ok(longest <= 15, `${file} has a function of ${longest} lines; keep each under 16`);
  }
  const dispatcher = code("dispatcher.ts");
  const lines = dispatcher.split("\n").filter((line) => line.trim() !== "").length;
  assert.ok(lines <= 70, `dispatcher.ts has ${lines} non-blank lines; keep it to 70`);
  assert.doesNotMatch(dispatcher, /\bswitch\b/, "the dispatcher should not switch on the channel");
  assert.doesNotMatch(dispatcher, /[!=]==?\s*["'`]|["'`]\s*[!=]==?/, "the dispatcher should not compare channel names");
  assert.doesNotMatch(dispatcher, /#\w+\s*[:=]/, "keep the dispatcher's fields as plain private fields");
  const lists = Object.values(new Dispatcher()).filter((value) => Array.isArray(value)).length;
  assert.ok(lists <= 2, "no parallel lists: keep each held message with its channel");
});

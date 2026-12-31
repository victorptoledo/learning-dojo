import assert from "node:assert/strict";
import { test } from "node:test";
import { LogIndex } from "../logIndex.ts";
import { within } from "./limit.ts";
import { seeded } from "./random.ts";

const LIMIT = 6_000;

type Random = (n: number) => number;

const letters = (random: Random, length: number) => Array.from({ length }, () => "ab"[random(2)]).join("");

const slowCount = (text: string, pattern: string) =>
  [...text].filter((_, i) => text.startsWith(pattern, i)).length;

test("every answer matches a slow model", () => {
  const random = seeded(1);
  for (let round = 0; round < 150; round++) {
    const log = new LogIndex();
    const model: string[] = [];
    const patterns: string[] = [];
    for (let step = 0; step < 60; step++) {
      const action = random(10);
      if (action === 0 || patterns.length === 0) {
        patterns.push(letters(random, 1 + random(3)));
        log.watch(patterns.at(-1)!);
      } else if (action < 5 || model.length === 0) {
        model.push(letters(random, random(12)));
        assert.equal(log.append(model.at(-1)!), model.length - 1);
      } else if (action < 7) {
        const at = random(model.length);
        model[at] = letters(random, random(12));
        log.replace(at, model[at]);
      }
      assert.equal(log.length, model.length);
      const pattern = patterns[random(patterns.length)]!;
      const from = random(model.length + 1);
      const to = from + random(model.length - from + 1);
      const slow = model.map((line) => slowCount(line, pattern));
      const context = `"${pattern}" in [${from}, ${to}) of ${model}`;
      assert.equal(log.count(pattern, from, to), slow.slice(from, to).reduce((a, b) => a + b, 0), context);
      assert.equal(log.firstLineWith(pattern, from), slow.findIndex((n, i) => i >= from && n > 0), context);
      if (from < to) {
        const most = Math.max(...slow.slice(from, to));
        assert.equal(log.busiestLine(pattern, from, to), slow.indexOf(most, from), context);
      }
      if (model.length > 0) {
        const at = random(model.length);
        assert.equal(log.line(at), model[at]);
      }
    }
  }
});

test("a pattern watched late counts the lines already there", () => {
  const log = new LogIndex();
  for (let i = 0; i < 100; i++) log.append(i % 7 === 0 ? "xyxyx" : "zzz");
  log.watch("xyx");
  assert.equal(log.count("xyx", 0, 100), 15 * 2);
  assert.deepEqual([0, 1, 99, 100].map((from) => log.firstLineWith("xyx", from)), [0, 7, -1, -1]);
  log.watch("xyx"); // again: nothing changes
  assert.equal(log.count("xyx", 0, 100), 30);
  assert.equal(log.busiestLine("xyx", 0, 100), 0);
  assert.equal(log.busiestLine("xyx", 8, 100), 14);
  assert.equal(log.busiestLine("xyx", 8, 14), 8, "all zero: the first line of the range");
});

test("matches overlap but never cross lines", () => {
  const log = new LogIndex();
  log.watch("abab");
  log.watch("ab");
  ["ababab", "ab", "ab"].forEach((line) => log.append(line));
  assert.equal(log.count("abab", 0, 3), 2);
  assert.equal(log.count("ab", 0, 3), 5);
  log.replace(0, "");
  assert.equal(log.count("abab", 0, 3), 0);
  assert.equal(log.firstLineWith("abab", 0), -1);
  assert.equal(log.line(0), "");
  assert.throws(() => log.append("ab\nab"), RangeError);
  assert.throws(() => log.replace(1, "x\ny"), RangeError);
  assert.equal(log.length, 3);
  assert.equal(log.line(1), "ab");
});

test("bad input is refused", () => {
  const log = new LogIndex();
  log.watch("e");
  log.append("e");
  log.append("ee");
  assert.throws(() => log.watch(""), RangeError);
  assert.throws(() => log.count("f", 0, 1), RangeError);
  assert.throws(() => log.firstLineWith("f", 0), RangeError);
  assert.throws(() => log.busiestLine("f", 0, 1), RangeError);
  assert.throws(() => log.busiestLine("e", 1, 1), RangeError);
  assert.throws(() => log.count("e", 0, 3), RangeError);
  assert.throws(() => log.count("e", 2, 1), RangeError);
  assert.throws(() => log.count("e", -1, 1), RangeError);
  assert.throws(() => log.firstLineWith("e", 3), RangeError);
  assert.throws(() => log.busiestLine("e", 0, 3), RangeError);
  assert.throws(() => log.replace(2, "e"), RangeError);
  assert.throws(() => log.line(2), RangeError);
  assert.throws(() => log.line(-1), RangeError);
  assert.equal(log.count("e", 0, 2), 3);
  assert.equal(log.count("e", 1, 1), 0);
});

// ---- scale ----

test("range questions over a large log", () => {
  const random = seeded(2);
  const words = ["ERROR", "WARN", "INFO", "timeout", "user=42", "user=7", "ok", "ab", "ba"];
  const size = 200_000;
  const lines = Array.from({ length: size }, () => Array.from({ length: 6 }, () => words[random(9)]).join(" "));
  const log = new LogIndex();
  within(LIMIT, () => {
    ["ERROR", "WARN", "timeout", "user=42", "ab"].forEach((pattern) => log.watch(pattern));
    lines.forEach((line) => log.append(line));
  });
  within(LIMIT, () => {
    let total = 0;
    for (let q = 0; q < 300_000; q++) {
      const [from, to] = [random(size / 4), size - random(size / 4)];
      total += log.count("ERROR", from, to);
      if (q % 3 === 0) log.replace(random(size), "ERROR ab ERROR");
      total += log.busiestLine("timeout", from, to);
    }
    assert.ok(total > 0);
  });
});

test("rare matches are found without a scan", () => {
  const random = seeded(3);
  const size = 300_000;
  const log = new LogIndex();
  log.watch("PANIC");
  within(LIMIT, () => {
    for (let i = 0; i < size; i++) log.append(`INFO all good ${i}`);
    log.replace(size - 1, "PANIC at the end");
    for (let q = 0; q < 200_000; q++) {
      const line = log.firstLineWith("PANIC", random(size));
      if (line !== size - 1) assert.fail(`firstLineWith is ${line}`);
    }
    log.replace(size - 1, "calm again");
    assert.equal(log.firstLineWith("PANIC", 0), -1);
  });
});

test("repetitive lines are counted with KMP", () => {
  const log = new LogIndex();
  const many = "a".repeat(1_000_000);
  within(LIMIT, () => {
    log.watch(many);
    log.watch(`${many}b`);
    log.append("a".repeat(4_000_000));
    assert.equal(log.count(many, 0, 1), 3_000_001);
    assert.equal(log.count(`${many}b`, 0, 1), 0);
  });
});

test("many appends keep append cheap", () => {
  const log = new LogIndex();
  log.watch("x");
  log.watch("yy");
  within(LIMIT, () => {
    for (let i = 0; i < 1_000_000; i++) log.append(i % 1_000 === 0 ? "xyyx" : "z");
    assert.equal(log.count("x", 0, 1_000_000), 2_000);
    assert.equal(log.count("yy", 0, 1_000_000), 1_000);
    assert.equal(log.firstLineWith("x", 998_001), 999_000);
  });
});

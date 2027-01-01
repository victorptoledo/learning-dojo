import assert from "node:assert/strict";
import { test } from "node:test";
import { LogIndex } from "../logIndex.ts";

test("the example of the README", () => {
  const log = new LogIndex();
  log.watch("ERROR");
  log.append("09:00 INFO start");
  log.append("09:01 ERROR disk ERROR retry");
  log.append("09:02 INFO ok");
  log.append("09:03 ERROR net");
  log.watch("aa");
  assert.equal(log.append("aaaa"), 4);
  assert.equal(log.count("ERROR", 0, 5), 3);
  assert.equal(log.count("aa", 0, 5), 3);
  assert.equal(log.firstLineWith("ERROR", 0), 1);
  assert.equal(log.firstLineWith("ERROR", 2), 3);
  assert.equal(log.busiestLine("ERROR", 0, 5), 1);
  log.replace(1, "09:01 INFO fixed");
  assert.equal(log.count("ERROR", 0, 5), 1);
  assert.equal(log.busiestLine("ERROR", 0, 5), 3);
  assert.equal(log.firstLineWith("ERROR", 4), -1);
});

test("questions need a watched pattern", () => {
  const log = new LogIndex();
  log.append("x");
  assert.throws(() => log.count("x", 0, 1), RangeError);
});

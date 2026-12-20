import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { describe, test } from "node:test";
import { addDays, bucketByDay, dayOf, daysBetween, decodeVisitor, encodeVisitor } from "../visits.ts";

describe("days", () => {
  test("addDays crosses months, years and leap days", () => {
    assert.equal(addDays("2024-02-28", 1), "2024-02-29");
    assert.equal(addDays("2023-02-28", 1), "2023-03-01");
    assert.equal(addDays("2025-12-31", 1), "2026-01-01");
    assert.equal(addDays("2026-03-01", -1), "2026-02-28");
    assert.equal(addDays("2026-01-31", 30), "2026-03-02");
    assert.equal(addDays("2026-10-25", 0), "2026-10-25");
    assert.equal(addDays("2026-03-28", 2), "2026-03-30");
  });

  test("daysBetween counts whole days, signed", () => {
    assert.equal(daysBetween("2026-01-01", "2026-12-31"), 364);
    assert.equal(daysBetween("2024-01-01", "2025-01-01"), 366);
    assert.equal(daysBetween("2026-03-30", "2026-03-28"), -2);
    assert.equal(daysBetween("2026-05-05", "2026-05-05"), 0);
  });

  test("invalid days throw RangeError", () => {
    for (const bad of ["2026-02-30", "2026-2-3", "hello", "2026-13-01", "", "2026-02-29"]) {
      assert.throws(() => addDays(bad, 1), RangeError, bad);
      assert.throws(() => daysBetween(bad, "2026-01-01"), RangeError, bad);
    }
  });

  test("dayOf uses UTC", () => {
    assert.equal(dayOf(Date.UTC(2026, 4, 5, 23, 59, 59)), "2026-05-05");
    assert.equal(dayOf(Date.UTC(2026, 4, 6, 0, 0, 0)), "2026-05-06");
  });
});

describe("bucketByDay", () => {
  test("groups by UTC day, keeping order", () => {
    const visits = [
      { visitor: "a", at: Date.UTC(2026, 0, 2, 10) },
      { visitor: "b", at: Date.UTC(2026, 0, 1, 23) },
      { visitor: "c", at: Date.UTC(2026, 0, 2, 1) },
      { visitor: "d", at: Date.UTC(2026, 0, 1, 0) },
    ];
    const buckets = bucketByDay(visits);
    assert.deepEqual([...buckets.keys()], ["2026-01-02", "2026-01-01"]);
    assert.deepEqual(buckets.get("2026-01-02")?.map((v) => v.visitor), ["a", "c"]);
    assert.deepEqual(buckets.get("2026-01-01")?.map((v) => v.visitor), ["b", "d"]);
  });

  test("works with any iterable and an empty one", () => {
    function* source() {
      yield { visitor: "x", at: 0 };
    }
    assert.deepEqual([...bucketByDay(source()).keys()], ["1970-01-01"]);
    assert.equal(bucketByDay([]).size, 0);
  });
});

describe("visitor ids", () => {
  test("encode as base64url without padding", () => {
    assert.equal(encodeVisitor(new Uint8Array([251, 255, 191])), "-_-_");
    assert.equal(encodeVisitor(new Uint8Array([1])), "AQ");
    assert.equal(encodeVisitor(new Uint8Array()), "");
  });

  test("round trip", () => {
    const bytes = new Uint8Array(Array.from({ length: 33 }, (_, i) => (i * 37) % 256));
    const back = decodeVisitor(encodeVisitor(bytes));
    assert.ok(back instanceof Uint8Array);
    assert.deepEqual([...back], [...bytes]);
  });

  test("rejects other characters", () => {
    assert.throws(() => decodeVisitor("ab+c"));
    assert.throws(() => decodeVisitor("ab/c"));
    assert.throws(() => decodeVisitor("ab*c"));
  });
});

describe("structure", () => {
  const source = readFileSync("visits.ts", "utf8")
    .replace(/\/\*[\s\S]*?\*\//g, "")
    .replace(/\/\/.*$/gm, "");

  test("structure: days with Temporal, not Date", () => {
    assert.match(source, /Temporal\.PlainDate/, "use Temporal.PlainDate for days");
    assert.doesNotMatch(source, /new Date\b|setUTCDate|getUTCDate|toISOString/, "Temporal replaces the Date arithmetic");
  });

  test("structure: getOrInsertComputed instead of get and set", () => {
    assert.match(source, /\.getOrInsertComputed\(/, "group with getOrInsertComputed");
    assert.doesNotMatch(source, /\.set\(/, "no manual set: getOrInsertComputed inserts the list");
  });

  test("structure: Uint8Array base64 instead of Buffer", () => {
    assert.match(source, /\.toBase64\(/);
    assert.match(source, /Uint8Array\.fromBase64\(/);
    assert.doesNotMatch(source, /\bBuffer\b/, "Buffer is not needed for base64 on 26");
  });
});

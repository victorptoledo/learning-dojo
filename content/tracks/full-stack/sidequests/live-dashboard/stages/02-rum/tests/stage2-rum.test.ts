import assert from "node:assert/strict";
import { test } from "node:test";
import {
  type Beacon,
  decodeVlq,
  type ErrorReport,
  fingerprint,
  groupErrors,
  originalPosition,
  parseMappings,
  type SourceMap,
  symbolicate,
  vitals,
} from "../live.ts";

const BASE64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";

function vlq(n: number): string {
  let v = n < 0 ? (-n << 1) | 1 : n << 1;
  let out = "";
  do {
    let digit = v & 31;
    v >>>= 5;
    if (v > 0) digit |= 32;
    out += BASE64[digit];
  } while (v > 0);
  return out;
}

// Absolute segments per generated line: [column, source, line, sourceColumn, name?], all 0-based.
function encode(lines: number[][][]): string {
  const prev = [0, 0, 0, 0, 0];
  return lines
    .map((segments) => {
      prev[0] = 0;
      return segments
        .map((s) => {
          const out = s.map((value, i) => vlq(value - prev[i]!)).join("");
          s.forEach((value, i) => {
            prev[i] = value;
          });
          return out;
        })
        .join(",");
    })
    .join(";");
}

const MAP: SourceMap = {
  version: 3,
  sources: ["src/cart.ts", "src/api.ts"],
  names: ["addItem", "fetchPrice"],
  mappings: encode([
    [[0, 0, 0, 0], [100, 0, 13, 4, 0], [250, 1, 6, 2, 1]],
    [[10, 1, 20, 0]],
  ]),
};
const MAPS = { "https://shop.example/app.min.js": MAP };

test("base64 VLQ values", () => {
  assert.deepEqual(decodeVlq("AAAA"), [0, 0, 0, 0]);
  assert.deepEqual(decodeVlq("AACA"), [0, 0, 1, 0]);
  assert.deepEqual(decodeVlq("gB"), [16]);
  assert.deepEqual(decodeVlq("D"), [-1]);
  assert.deepEqual(decodeVlq("2HQE"), [123, 8, 2]);
  assert.throws(() => decodeVlq("g"), /unterminated/);
  assert.throws(() => decodeVlq("A!"), /invalid base64 digit/);
});

test("mappings are relative, and the column restarts on every line", () => {
  assert.equal(MAP.mappings, "AAAA,oGAaIA,sJCPFC;UAcF");
  assert.deepEqual(parseMappings(MAP.mappings), [
    [
      { column: 0, source: 0, line: 0, sourceColumn: 0 },
      { column: 100, source: 0, line: 13, sourceColumn: 4, name: 0 },
      { column: 250, source: 1, line: 6, sourceColumn: 2, name: 1 },
    ],
    [{ column: 10, source: 1, line: 20, sourceColumn: 0 }],
  ]);
  assert.deepEqual(parseMappings("A,AAAA;;"), [[{ column: 0, source: 0, line: 0, sourceColumn: 0 }], [], []]);
  assert.throws(() => parseMappings("AA"), /1, 4 or 5 values, not 2/);
});

test("a minified position maps back to the source", () => {
  assert.deepEqual(originalPosition(MAP, 1, 101), { source: "src/cart.ts", line: 14, column: 5, name: "addItem" });
  assert.deepEqual(originalPosition(MAP, 1, 200), { source: "src/cart.ts", line: 14, column: 5, name: "addItem" });
  assert.deepEqual(originalPosition(MAP, 1, 251), { source: "src/api.ts", line: 7, column: 3, name: "fetchPrice" });
  assert.deepEqual(originalPosition(MAP, 2, 11), { source: "src/api.ts", line: 21, column: 1, name: null });
  assert.equal(originalPosition(MAP, 2, 5), null);
  assert.equal(originalPosition(MAP, 9, 1), null);
});

const STACK = [
  'TypeError: Cannot read "price" of item 42',
  "    at a (https://shop.example/app.min.js:1:101)",
  "    at https://shop.example/app.min.js:1:251",
  "    at https://cdn.other.example/lib.js:1:5",
].join("\n");

test("stack traces become readable", () => {
  assert.equal(
    symbolicate(STACK, MAPS),
    [
      'TypeError: Cannot read "price" of item 42',
      "    at addItem (src/cart.ts:14:5)",
      "    at fetchPrice (src/api.ts:7:3)",
      "    at https://cdn.other.example/lib.js:1:5",
    ].join("\n"),
  );
  assert.equal(symbolicate("    at b (https://shop.example/app.min.js:2:11)", MAPS), "    at b (src/api.ts:21:1)");
});

function report(message: string, stack: string, release = "web@1.4.0", page = "/cart"): ErrorReport {
  return { message, stack, release, page };
}

test("one fingerprint per bug, whatever the data", () => {
  const a = report('Cannot read "price" of item 42', STACK);
  const b = report('Cannot read "qty" of item 7', STACK.replace(":1:101", ":1:180"));
  assert.equal(fingerprint(a, MAPS), "Cannot read <s> of item <n> @ addItem (src/cart.ts:14:5)");
  assert.equal(fingerprint(a, MAPS), fingerprint(b, MAPS));
  assert.equal(fingerprint(report("Script error.", ""), MAPS), "Script error. @ <no frame>");
});

test("errors grouped by fingerprint, the most frequent first", () => {
  const groups = groupErrors(
    [
      report('Cannot read "price" of item 42', STACK),
      report("Network failed", "    at https://shop.example/app.min.js:2:11", "web@1.4.0", "/checkout"),
      report('Cannot read "qty" of item 7', STACK, "web@1.4.1", "/product"),
      report('Cannot read "id" of item 1', STACK, "web@1.4.1"),
    ],
    MAPS,
  );
  assert.deepEqual(groups, [
    {
      fingerprint: "Cannot read <s> of item <n> @ addItem (src/cart.ts:14:5)",
      count: 3,
      releases: ["web@1.4.0", "web@1.4.1"],
      pages: ["/cart", "/product"],
    },
    { fingerprint: "Network failed @ <anonymous> (src/api.ts:21:1)", count: 1, releases: ["web@1.4.0"], pages: ["/checkout"] },
  ]);
});

test("Core Web Vitals at the 75th percentile, rated", () => {
  const beacons: Beacon[] = [];
  for (const value of [1800, 2100, 2600, 3900]) beacons.push({ page: "/", device: "mobile", name: "LCP", value });
  for (const value of [900, 1000]) beacons.push({ page: "/", device: "desktop", name: "LCP", value });
  for (const value of [0.02, 0.3, 0.05]) beacons.push({ page: "/", device: "mobile", name: "CLS", value });
  for (const value of [120, 650, 180, 90, 210]) beacons.push({ page: "/", device: "mobile", name: "INP", value });
  beacons.push({ page: "/cart", device: "mobile", name: "INP", value: 300 });
  assert.deepEqual(vitals(beacons), [
    { page: "/", device: "desktop", name: "LCP", p75: 1000, rating: "good", samples: 2 },
    { page: "/", device: "mobile", name: "LCP", p75: 2600, rating: "needs-improvement", samples: 4 },
    { page: "/", device: "mobile", name: "INP", p75: 210, rating: "needs-improvement", samples: 5 },
    { page: "/", device: "mobile", name: "CLS", p75: 0.3, rating: "poor", samples: 3 },
    { page: "/cart", device: "mobile", name: "INP", p75: 300, rating: "needs-improvement", samples: 1 },
  ]);
});

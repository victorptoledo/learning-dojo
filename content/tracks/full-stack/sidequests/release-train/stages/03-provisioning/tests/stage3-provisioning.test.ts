import assert from "node:assert/strict";
import { test } from "node:test";
import { plan, type Resource } from "../release.ts";

const ACTUAL: Resource[] = [
  { id: "db", type: "database", props: { engine: "postgres15", size: "small", region: "eu" }, protected: true },
  { id: "api", type: "function", props: { runtime: "node22", memory: 512 }, dependsOn: ["db", "queue"] },
  { id: "queue", type: "queue", props: { fifo: false } },
  { id: "old-cache", type: "cache", props: { size: 1 } },
  { id: "old-worker", type: "function", props: { runtime: "node20" }, dependsOn: ["old-cache"] },
];

test("a plan creates, updates and replaces in dependency order, then deletes dependents first", () => {
  const desired: Resource[] = [
    { id: "api", type: "function", props: { runtime: "node24", memory: 1024 }, dependsOn: ["db", "queue", "bucket"] },
    { id: "bucket", type: "bucket", props: { name: "uploads", region: "eu" } },
    { id: "db", type: "database", props: { engine: "postgres15", size: "large", region: "eu" }, protected: true },
    { id: "queue", type: "queue", props: { fifo: false } },
  ];
  assert.deepEqual(plan(desired, ACTUAL), [
    "+ create bucket",
    "~ update db (size: small -> large)",
    "-/+ replace api (runtime: node22 -> node24)",
    "- delete old-worker",
    "- delete old-cache",
  ]);
});

test("nothing to do is an empty plan", () => {
  assert.deepEqual(plan(ACTUAL, ACTUAL), []);
});

test("new and removed properties are changes too", () => {
  assert.deepEqual(plan([{ id: "q", type: "queue", props: { fifo: true, retention: 7 } }], [{ id: "q", type: "queue", props: { fifo: false, dlq: "x" } }]), [
    "-/+ replace q (fifo: false -> true)",
  ]);
  assert.deepEqual(plan([{ id: "c", type: "cache", props: { ttl: 60 } }], [{ id: "c", type: "cache", props: { size: 2 } }]), [
    "~ update c (size: 2 -> (none), ttl: (none) -> 60)",
  ]);
  assert.deepEqual(plan([{ id: "x", type: "queue", props: {} }], [{ id: "x", type: "cache", props: {} }]), ["-/+ replace x (type: cache -> queue)"]);
});

test("protected resources are never destroyed", () => {
  const desired: Resource[] = [{ id: "db", type: "database", props: { engine: "postgres16", size: "small", region: "eu" } }];
  assert.throws(() => plan(desired, ACTUAL.slice(0, 1)), /db is protected and would be replaced/);
  assert.throws(() => plan([], ACTUAL.slice(0, 1)), /db is protected and would be deleted/);
});

test("bad graphs are refused", () => {
  assert.throws(() => plan([{ id: "a", type: "x", props: {}, dependsOn: ["b"] }], []), /a depends on unknown b/);
  assert.throws(
    () => plan([{ id: "a", type: "x", props: {}, dependsOn: ["b"] }, { id: "b", type: "x", props: {}, dependsOn: ["a"] }], []),
    /dependency cycle: a -> b -> a/,
  );
});

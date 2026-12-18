import assert from "node:assert/strict";
import { test } from "node:test";
import { checkMigrations, type Release } from "../release.ts";

const INITIAL = ["orders.id", "orders.customer", "orders.note", "orders.amount"];

test("expand, migrate, contract: renaming a column over three releases", () => {
  const releases: Release[] = [
    { version: "v1", steps: [], reads: ["orders.id", "orders.note", "orders.amount"], inserts: ["orders"] },
    {
      version: "v2",
      steps: [{ op: "addColumn", column: "orders.total_cents" }],
      reads: ["orders.id", "orders.note", "orders.amount", "orders.total_cents"],
      inserts: ["orders"],
    },
    { version: "v3", steps: [], reads: ["orders.id", "orders.total_cents"], inserts: ["orders"] },
    { version: "v4", steps: [{ op: "dropColumn", column: "orders.amount" }, { op: "dropColumn", column: "orders.note" }], reads: ["orders.id", "orders.total_cents"], inserts: ["orders"] },
  ];
  assert.deepEqual(checkMigrations(INITIAL, releases), []);
});

test("the shortcut breaks the release that is still running", () => {
  const releases: Release[] = [
    { version: "v1", steps: [], reads: ["orders.id", "orders.amount", "orders.note"], inserts: ["orders"] },
    {
      version: "v2",
      steps: [
        { op: "renameColumn", column: "orders.amount", to: "orders.total_cents" },
        { op: "dropColumn", column: "orders.note" },
        { op: "addColumn", column: "orders.currency", notNull: true },
        { op: "addColumn", column: "orders.channel", notNull: true, hasDefault: true },
      ],
      reads: ["orders.id", "orders.total_cents", "orders.currency", "orders.discount"],
      inserts: ["orders"],
    },
  ];
  assert.deepEqual(checkMigrations(INITIAL, releases), [
    "v2: renames orders.amount while v1 still reads it",
    "v2: drops orders.note while v1 still reads it",
    "v2: adds orders.currency NOT NULL without a default while v1 inserts into orders",
    "v2: reads orders.discount, which does not exist",
  ]);
});

test("steps must make sense against the schema so far", () => {
  const releases: Release[] = [
    { version: "v1", steps: [{ op: "addColumn", column: "orders.id" }, { op: "dropColumn", column: "orders.ghost" }], reads: [], inserts: [] },
    { version: "v2", steps: [{ op: "addColumn", column: "audit.who", notNull: true }], reads: ["audit.who"], inserts: [] },
  ];
  assert.deepEqual(checkMigrations(INITIAL, releases), ["v1: orders.id already exists", "v1: orders.ghost does not exist"]);
});

test("the first release has no predecessor to protect", () => {
  assert.deepEqual(
    checkMigrations(INITIAL, [{ version: "v1", steps: [{ op: "dropColumn", column: "orders.note" }, { op: "addColumn", column: "orders.x", notNull: true }], reads: ["orders.x"], inserts: ["orders"] }]),
    [],
  );
});

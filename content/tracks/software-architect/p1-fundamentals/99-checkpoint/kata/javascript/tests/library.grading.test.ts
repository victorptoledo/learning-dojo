import assert from "node:assert/strict";
import { test } from "node:test";
import * as loansFile from "../library/adapters/inMemoryLoans.ts";
import { scan } from "./gradingGraph.ts";
import { InMemoryLoans } from "../library/adapters/inMemoryLoans.ts";
import { createLibrary } from "../library/app.ts";
import { LoanRefusedError } from "../library/domain/loan.ts";
import { LoanPolicy } from "../library/domain/loanPolicy.ts";

const GRAPH = scan("library");

/** A library with five books, a clock the test moves and a notifier it reads. */
function newWorld() {
  const sent: string[] = [];
  let today = "2026-03-01";
  const library = createLibrary(() => today, { send: (memberId, message) => void sent.push(`${memberId}: ${message}`) });
  for (const isbn of ["b1", "b2", "b3", "b4", "b5"]) library.books.add({ isbn, title: `Book ${isbn}` });
  return {
    sent,
    advance: (days: number) => void (today = new Date(Date.parse(today) + days * 86_400_000).toISOString().slice(0, 10)),
    borrow: (memberId: string, isbn: string) => library.borrowBook.borrow(memberId, isbn),
    giveBack: (isbn: string) => library.returnBook.giveBack(isbn),
  };
}

function uses(folder: string, forbidden: RegExp): string[] {
  return [...GRAPH]
    .filter(([file]) => file.startsWith(folder))
    .flatMap(([file, targets]) => [...targets].filter((used) => forbidden.test(used)).map((used) => `${file} -> ${used}`));
}

function refused(message: string) {
  return (error: unknown) => error instanceof LoanRefusedError && error.message === message;
}

test("structure: the domain uses only itself", () => {
  assert.ok(GRAPH.has("library/domain/loanPolicy.ts"), "the scan found no library files");
  assert.deepEqual(uses("library/domain/", /^library\/(application|adapters)\/|^library\/[^/]+$|^ambient$/), []);
});

test("structure: the application uses no adapter", () => {
  assert.deepEqual(uses("library/application/", /^library\/adapters\/|^library\/[^/]+$|^ambient$/), []);
});

test("InMemoryLoans is no longer a global", () => {
  const exported: unknown[] = [...Object.values(loansFile), ...Object.values(InMemoryLoans)];
  assert.ok(!exported.some((value) => value instanceof InMemoryLoans));
});

test("two libraries do not share loans", () => {
  newWorld().borrow("ada", "b1");
  newWorld().borrow("bob", "b1");
});

test("a loan runs fourteen days from the clock", () => {
  const world = newWorld();
  assert.deepEqual(world.borrow("ada", "b1"), {
    isbn: "b1",
    memberId: "ada",
    borrowedOn: "2026-03-01",
    dueOn: "2026-03-15",
  });
  assert.deepEqual(world.sent, ["ada: Due back on 2026-03-15"]);
});

test("unknown and lent books are refused", () => {
  const world = newWorld();
  assert.throws(() => world.borrow("ada", "nope"), { name: "RangeError", message: "unknown book nope" });
  world.borrow("ada", "b1");
  assert.throws(() => world.borrow("bob", "b1"), refused("already on loan: b1"));
});

test("a fourth loan is refused", () => {
  const world = newWorld();
  for (const isbn of ["b1", "b2", "b3"]) world.borrow("ada", isbn);
  assert.throws(() => world.borrow("ada", "b4"), refused("member has 3 loans"));
  world.borrow("bob", "b4");
});

test("an overdue loan blocks new loans before the count does", () => {
  const world = newWorld();
  world.borrow("ada", "b1");
  world.advance(14);
  world.borrow("ada", "b2");
  world.borrow("ada", "b3");
  world.advance(1);
  assert.throws(() => world.borrow("ada", "b4"), refused("member has an overdue loan"));
});

test("an on-time return costs nothing and sends nothing", () => {
  const world = newWorld();
  world.borrow("ada", "b1");
  world.advance(14);
  assert.equal(world.giveBack("b1"), 0);
  assert.equal(world.sent.length, 1);
  world.borrow("bob", "b1");
});

test("a late return is charged and told", () => {
  const world = newWorld();
  world.borrow("ada", "b1");
  world.advance(17);
  assert.equal(world.giveBack("b1"), 75);
  assert.deepEqual(world.sent.slice(1), ["ada: Late fee: 75 cents"]);
});

test("the late fee is capped", () => {
  const world = newWorld();
  world.borrow("ada", "b1");
  world.advance(200);
  assert.equal(world.giveBack("b1"), 1000);
});

test("returning a book that is not lent fails", () => {
  assert.throws(() => newWorld().giveBack("b1"), { name: "RangeError", message: "not on loan: b1" });
});

test("the policy is pure", () => {
  const policy = new LoanPolicy();
  assert.equal(policy.dueDate("2026-01-10"), "2026-01-24");
  policy.checkCanBorrow([], "2026-01-10");
  const late = { isbn: "x", memberId: "ada", borrowedOn: "2025-12-01", dueOn: "2025-12-15" };
  assert.throws(() => policy.checkCanBorrow([late], "2026-01-10"), LoanRefusedError);
});

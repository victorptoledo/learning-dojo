// Characterisation tests: they pin today's behaviour, so they pass before and after the
// refactoring. Keep them green after every small step.
import assert from "node:assert/strict";
import { test } from "node:test";
import { addDays } from "../dates.ts";
import { LibraryService } from "../libraryService.ts";

const DAY = "2026-01-05";

function library(): LibraryService {
  const library = new LibraryService();
  library.addBook("111", "Dune");
  library.addBook("222", "Emma");
  library.addMember("sam", "student");
  library.addMember("pat", "staff");
  library.addMember("gus", "guest");
  return library;
}

test("loan periods depend on the member type", () => {
  const lib = library();
  assert.equal(lib.borrow("sam", "111", DAY), addDays(DAY, 14));
  assert.equal(lib.borrow("gus", "222", DAY), addDays(DAY, 7));
  assert.deepEqual(lib.outbox(), ['sam: you borrowed "Dune", due 2026-01-19', 'gus: you borrowed "Emma", due 2026-01-12']);
});

test("late returns cost by member type", () => {
  const lib = library();
  lib.borrow("sam", "111", DAY);
  assert.equal(lib.giveBack("sam", "111", addDays(DAY, 17)), 30);
  lib.borrow("gus", "111", DAY);
  assert.equal(lib.giveBack("gus", "111", addDays(DAY, 10)), 150);
  assert.equal(lib.fines("sam"), 30);
  assert.equal(lib.outbox().at(-1), 'gus: "Dune" was 3 days late, fee 1.50');
});

test("the overdue report lists late loans", () => {
  const lib = library();
  lib.borrow("gus", "111", DAY);
  lib.borrow("pat", "222", DAY);
  assert.equal(lib.overdueReport(addDays(DAY, 15)), "Overdue on 2026-01-20:\n- gus Dune (8 days)");
  assert.equal(lib.overdueReport(DAY), "Nothing overdue");
  assert.throws(() => lib.borrow("sam", "111", DAY));
});

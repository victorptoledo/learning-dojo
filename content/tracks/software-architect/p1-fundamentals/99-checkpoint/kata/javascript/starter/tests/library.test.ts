import assert from "node:assert/strict";
import { test } from "node:test";
import { createLibrary } from "../library/app.ts";

test("a loan is due in two weeks and the member is told", () => {
  const sent: string[] = [];
  const notifier = { send: (memberId: string, message: string) => void sent.push(`${memberId}: ${message}`) };
  const library = createLibrary(() => "2026-03-01", notifier);
  library.books.add({ isbn: "978-0", title: "Domain-Driven Design" });
  assert.equal(library.borrowBook.borrow("ada", "978-0").dueOn, "2026-03-15");
  assert.deepEqual(sent, ["ada: Due back on 2026-03-15"]);
});

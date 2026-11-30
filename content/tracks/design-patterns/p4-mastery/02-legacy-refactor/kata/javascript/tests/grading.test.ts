import assert from "node:assert/strict";
import { readdirSync } from "node:fs";
import { test } from "node:test";
import { addDays } from "../dates.ts";
import { LibraryService } from "../libraryService.ts";
import { MemberType } from "../memberType.ts";
import { code, count, rawSource } from "./support.ts";

const DAY = "2026-02-02";
const days = (n: number) => addDays(DAY, n);

function library(): LibraryService {
  const lib = new LibraryService();
  for (let i = 1; i <= 12; i++) {
    lib.addBook(`b${i}`, `Book ${i}`);
  }
  lib.addMember("sam", "student");
  lib.addMember("pat", "staff");
  lib.addMember("gus", "guest");
  return lib;
}

const argument = (message: string) => ({ name: "RangeError", message });
const state = (message: string) => ({ name: "Error", message });

test("registration is validated as before", () => {
  const lib = library();
  assert.throws(() => lib.addBook("b1", "Again"), argument("book exists: b1"));
  assert.throws(() => lib.addBook(" ", "X"), argument("isbn is required"));
  assert.throws(() => lib.addBook("b99", undefined), argument("title is required"));
  assert.throws(() => lib.addMember("al", "alien"), argument("unknown member type: alien"));
  assert.throws(() => lib.addMember("sam", "guest"), argument("member exists: sam"));
  assert.throws(() => lib.addMember("", "guest"), argument("member id is required"));
});

test("loan limits and periods per type", () => {
  const lib = library();
  for (let i = 1; i <= 3; i++) {
    lib.borrow("sam", `b${i}`, DAY);
  }
  assert.throws(() => lib.borrow("sam", "b4", DAY), state("loan limit reached: sam"));
  lib.borrow("gus", "b4", DAY);
  assert.throws(() => lib.borrow("gus", "b5", DAY), state("loan limit reached: gus"));
  for (let i = 5; i <= 12; i++) {
    assert.equal(lib.borrow("pat", `b${i}`, DAY), days(28));
  }
  assert.throws(() => lib.borrow("pat", "b1", DAY), state("already on loan: b1"));
  assert.throws(() => lib.borrow("zed", "b1", DAY), argument("unknown member: zed"));
  assert.throws(() => lib.borrow("pat", "b77", DAY), argument("unknown book: b77"));
});

test("fees by type with the student cap", () => {
  const lib = library();
  lib.borrow("sam", "b1", DAY);
  assert.equal(lib.giveBack("sam", "b1", days(14 + 80)), 500);
  lib.borrow("pat", "b2", DAY);
  assert.equal(lib.giveBack("pat", "b2", days(300)), 0);
  lib.borrow("gus", "b3", DAY);
  assert.equal(lib.giveBack("gus", "b3", days(7)), 0);
  lib.borrow("gus", "b3", DAY);
  assert.equal(lib.giveBack("gus", "b3", days(27)), 1000);
  assert.equal(lib.fines("gus"), 1000);
  assert.equal(lib.outbox().at(-1), 'gus: "Book 3" was 20 days late, fee 10.00');
  assert.throws(() => lib.giveBack("gus", "b3", DAY), state("gus has not borrowed b3"));
});

test("unpaid fines block borrowing until paid", () => {
  const lib = library();
  lib.borrow("gus", "b1", DAY);
  lib.giveBack("gus", "b1", days(18));
  assert.equal(lib.fines("gus"), 550);
  assert.throws(() => lib.borrow("gus", "b2", DAY), state("unpaid fines: gus"));
  assert.throws(() => lib.payFine("gus", 600), argument("payment exceeds fines: 550"));
  assert.throws(() => lib.payFine("gus", 0), argument("payment must be positive"));
  lib.payFine("gus", 50);
  assert.equal(lib.fines("gus"), 500);
  assert.equal(lib.borrow("gus", "b2", DAY), days(7), "exactly 5.00 owed still allows a loan");
  assert.throws(() => lib.fines("nobody"), argument("unknown member: nobody"));
});

test("the overdue report is sorted by member then isbn", () => {
  const lib = library();
  lib.borrow("pat", "b9", DAY);
  lib.borrow("sam", "b2", DAY);
  lib.borrow("sam", "b1", DAY);
  lib.borrow("gus", "b5", DAY);
  assert.equal(
    lib.overdueReport(days(30)),
    "Overdue on 2026-03-04:\n- gus Book 5 (23 days)\n- pat Book 9 (2 days)\n- sam Book 1 (16 days)\n- sam Book 2 (16 days)",
  );
  assert.equal(lib.overdueReport(days(7)), "Nothing overdue");
});

test("member types are a type, not strings", () => {
  assert.deepEqual(
    MemberType.values().map((type) => type.name),
    ["STUDENT", "STAFF", "GUEST"],
  );
  assert.equal(MemberType.parse("staff"), MemberType.STAFF);
  assert.equal(MemberType.STUDENT.maxLoans, 3);
  assert.equal(MemberType.STAFF.loanDays, 28);
  assert.equal(MemberType.STUDENT.lateFeeCents(51), 500);
  assert.equal(MemberType.GUEST.lateFeeCents(7), 350);
  assert.throws(() => MemberType.parse("Student "), RangeError);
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

test("structure: the member type is spelled once", () => {
  const mentions = sources().reduce((sum, file) => sum + count(rawSource(file), /["'`]student["'`]/), 0);
  assert.ok(mentions <= 1, `the text "student" should appear at most once (when parsing); found ${mentions}`);
});

test("structure: no long functions and no primitive obsession", () => {
  for (const file of sources()) {
    const text = code(file);
    const longest = Math.max(0, ...bodyLengths(text));
    assert.ok(longest <= 15, `${file} has a function of ${longest} lines; keep each under 16`);
    assert.doesNotMatch(text, /\[\s*\d+\s*\]/, `${file}: replace tuples used as records with real types (no indexing with a number)`);
    assert.doesNotMatch(text, /\binstanceof\b/, `${file}: no instanceof`);
  }
  const service = code("libraryService.ts");
  const lines = service.split("\n").filter((line) => line.trim() !== "").length;
  assert.ok(lines <= 110, `libraryService.ts still has ${lines} lines; move rules out of it (at most 110)`);
  assert.doesNotMatch(service, /[!=]==?\s*["'`]|["'`]\s*[!=]==?/, "libraryService.ts should not compare strings to literals");
  assert.doesNotMatch(service, /\b(padStart|toFixed)\b/, "libraryService.ts should not format money itself");
});

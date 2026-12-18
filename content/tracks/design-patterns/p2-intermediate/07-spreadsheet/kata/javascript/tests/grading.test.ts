import assert from "node:assert/strict";
import { test } from "node:test";
import { parse } from "../formula.ts";
import { Range } from "../range.ts";
import { CsvFormat, type Format, FormulasReport, MarkdownFormat, ValuesReport } from "../report.ts";
import { Sheet, Snapshot } from "../sheet.ts";
import { classBody, code } from "./support.ts";

/** A format the grader invents: every report must write through it unchanged. */
class Tsv implements Format {
  table(header: string[], rows: string[][]): string {
    return [header, ...rows].map((cells) => `${cells.join("\t")}\n`).join("");
  }
}

const zero = () => 0;

function sample(): Sheet {
  const sheet = new Sheet();
  sheet.set("A1", "2");
  sheet.set("B1", "=A1*3");
  sheet.set("A2", "2.5");
  return sheet;
}

test("formulas follow precedence and parentheses", () => {
  assert.equal(parse("1+2*3").eval(zero), 7);
  assert.equal(parse("(1+2)*3").eval(zero), 9);
  assert.equal(parse("10-4-3").eval(zero), 3);
  assert.equal(parse("8/4/2").eval(zero), 1);
  assert.equal(parse(" 2 * ( 3 + 4 ) ").eval(zero), 14);
  assert.equal(parse("2.5*2").eval(zero), 5);
});

test("formulas read cells and sums", () => {
  const values = new Map([["A1", 1], ["B1", 2], ["C1", 3], ["B2", 4], ["C2", 5]]);
  const expr = parse("A1+SUM(B1:C2)*2");
  assert.equal(expr.eval((name) => values.get(name) ?? 0), 29);
  assert.deepEqual([...expr.refs()].sort(), ["A1", "B1", "B2", "C1", "C2"]);
  assert.equal(parse("1+2").refs().size, 0);
});

test("bad formulas are rejected", () => {
  for (const bad of ["", "1+", "(1", "1)", "A0", "a1", "AA1", "A100", "SUM(A1)", "SUM(B2:A1)", "1 2", "1.", "2*/3"]) {
    assert.throws(() => parse(bad), Error, bad);
  }
});

test("structure: each kind of expression is its own class", () => {
  const kinds = new Set(["1", "A1", "1+2", "SUM(A1:A2)"].map((text) => Object.getPrototypeOf(parse(text)).constructor));
  assert.equal(kinds.size, 4, "a number, a reference, an operation and a SUM should be four classes implementing Expr");
});

test("ranges walk row by row", () => {
  assert.deepEqual([...Range.parse("A1:C2")], ["A1", "B1", "C1", "A2", "B2", "C2"]);
  assert.deepEqual([...Range.parse("B3:B3")], ["B3"]);
  assert.equal([...Range.parse("A1:Z99")].length, 26 * 99);
  const range = Range.parse("A1:B1");
  const first = range[Symbol.iterator]();
  const second = range[Symbol.iterator]();
  assert.equal(first.next().value, "A1");
  assert.equal(first.next().value, "B1");
  assert.equal(first.next().done, true);
  assert.equal(second.next().value, "A1", "each iterator walks the range on its own");
});

test("bad ranges are rejected", () => {
  for (const bad of ["C2:A1", "A2:A1", "A1", "A1:", "a1:b2", "A0:B1", "A1:B100"]) {
    assert.throws(() => Range.parse(bad), Error, bad);
  }
});

test("structure: a range computes its cells as it goes", () => {
  const generator = Object.getPrototypeOf(function* () {}).constructor;
  assert.ok(Range.prototype[Symbol.iterator] instanceof generator, "Range's [Symbol.iterator] should be a generator method (*[Symbol.iterator])");
  const body = classBody(code("range.ts"), "Range");
  assert.doesNotMatch(body, /\[\]|Array|new Set|new Map|\.push\(/, "Range should not store the list of its cells");
});

test("formulas follow their inputs", () => {
  const sheet = new Sheet();
  sheet.set("A1", "2");
  sheet.set("B1", "=A1*3");
  assert.equal(sheet.value("B1"), 6);
  sheet.set("A1", "5");
  assert.equal(sheet.value("B1"), 15);
  sheet.set("C1", "=B1+A1");
  assert.equal(sheet.value("C1"), 20);
  sheet.set("A2", "-3.5");
  assert.equal(sheet.value("A2"), -3.5);
  assert.equal(sheet.input("B1"), "=A1*3");
  assert.equal(sheet.value("Z9"), 0);
  assert.equal(sheet.input("Z9"), "");
});

test("set returns the changed cells in dependency order", () => {
  const sheet = new Sheet();
  sheet.set("A1", "1");
  sheet.set("B1", "=A1+1");
  sheet.set("C1", "=A1*2");
  sheet.set("D1", "=B1+C1");
  sheet.set("E1", "=A1*0");
  const changed = sheet.set("A1", "2");
  assert.deepEqual([...changed].sort(), ["A1", "B1", "C1", "D1"], "E1 stays 0, so it did not change");
  assert.equal(changed[0], "A1");
  assert.equal(changed.at(-1), "D1");
  assert.equal(sheet.value("D1"), 7);
  assert.deepEqual(sheet.set("A1", "2"), []);
  assert.deepEqual(sheet.set("F1", "=1+1"), ["F1"]);
});

test("clearing a cell updates its dependents", () => {
  const sheet = new Sheet();
  sheet.set("A1", "4");
  sheet.set("B1", "=A1+1");
  assert.deepEqual(sheet.set("A1", ""), ["A1", "B1"]);
  assert.equal(sheet.value("B1"), 1);
  assert.equal(sheet.input("A1"), "");
});

test("cycles are refused and change nothing", () => {
  const sheet = new Sheet();
  sheet.set("A1", "1");
  sheet.set("B1", "=A1+1");
  assert.throws(() => sheet.set("A1", "=B1"));
  assert.equal(sheet.input("A1"), "1");
  assert.equal(sheet.value("B1"), 2);
  assert.throws(() => sheet.set("C1", "=C1"));
  assert.equal(sheet.input("C1"), "");
  assert.throws(() => sheet.set("D1", "=SUM(A1:E1)"));
  assert.deepEqual(sheet.set("D1", "=SUM(A1:C1)"), ["D1"]);
  assert.equal(sheet.value("D1"), 3);
});

test("bad inputs are rejected", () => {
  const sheet = new Sheet();
  sheet.set("A1", "1");
  for (const [name, input] of [["A1", "abc"], ["A1", "=1+"], ["a1", "1"], ["A1", "1e3"]] as const) {
    assert.throws(() => sheet.set(name, input), Error, `${name} ${input}`);
  }
  assert.equal(sheet.input("A1"), "1");
});

test("structure: cells do not know each other", () => {
  const body = classBody(code("cell.ts"), "Cell");
  assert.doesNotMatch(body, /\bSheet\b|:\s*Cell\b|Cell\[\]|Map<|Set<|\[\]/, "a Cell talks to other cells only through the Sheet, so it should not hold them");
});

test("snapshots restore values, inputs and styles", () => {
  const sheet = sample();
  sheet.style("A1", true, "red");
  const red = sheet.styleOf("A1");
  const snapshot = sheet.save();
  sheet.set("A1", "10");
  sheet.set("C1", "=B1");
  sheet.style("A1", false, "blue");
  assert.equal(sheet.value("C1"), 30);
  sheet.restore(snapshot);
  assert.equal(sheet.value("B1"), 6);
  assert.equal(sheet.input("A1"), "2");
  assert.equal(sheet.input("C1"), "");
  assert.equal(sheet.value("C1"), 0);
  assert.ok(sheet.styleOf("A1") === red);
  sheet.set("A1", "4");
  assert.equal(sheet.value("B1"), 12, "after a restore the formulas still follow their inputs");
  sheet.restore(snapshot);
  assert.equal(sheet.value("B1"), 6, "a snapshot does not change after it is taken");
});

test("structure: a snapshot is opaque", () => {
  const snapshot = sample().save();
  assert.ok(snapshot instanceof Snapshot);
  assert.deepEqual(Object.keys(snapshot), [], "only the Sheet may read a Snapshot: keep its state in #private fields");
  assert.deepEqual(Object.getOwnPropertyNames(Snapshot.prototype).filter((name) => !name.startsWith("#")), ["constructor"], "a Snapshot has no methods of its own");
});

test("styles are shared between cells that look the same", () => {
  const sheet = new Sheet();
  assert.equal(sheet.distinctStyles(), 1);
  assert.ok(sheet.styleOf("A1") === sheet.styleOf("B2"));
  assert.deepEqual({ ...sheet.styleOf("A1") }, { bold: false, color: "black" });
  for (const name of Range.parse("A1:Z99")) sheet.style(name, Number(name.slice(1)) % 2 === 0, "red");
  assert.equal(sheet.distinctStyles(), 3);
  assert.ok(sheet.styleOf("A2") === sheet.styleOf("Z98"));
  assert.ok(sheet.styleOf("A1") === sheet.styleOf("Q37"));
  assert.ok(sheet.styleOf("A1") !== sheet.styleOf("A2"));
  assert.equal(sheet.styleOf("A1").color, "red");
  assert.equal(sheet.styleOf("A1").bold, false);
});

test("structure: a style cannot change", () => {
  const sheet = new Sheet();
  sheet.style("A1", true, "red");
  assert.ok(Object.isFrozen(sheet.styleOf("A1")), "Style is shared, so freeze it");
  assert.ok(Object.isFrozen(sheet.styleOf("B1")), "the plain style is shared too");
});

test("reports in CSV and Markdown", () => {
  const sheet = sample();
  const range = Range.parse("A1:B2");
  assert.equal(new ValuesReport(new CsvFormat()).render(sheet, range), "#,A,B\n1,2,6\n2,2.5,0\n");
  assert.equal(
    new ValuesReport(new MarkdownFormat()).render(sheet, range),
    "| # | A | B |\n| --- | --- | --- |\n| 1 | 2 | 6 |\n| 2 | 2.5 | 0 |\n",
  );
  assert.equal(new FormulasReport(new CsvFormat()).render(sheet, range), "#,A,B\n1,2,=A1*3\n2,2.5,\n");
  assert.equal(new ValuesReport(new CsvFormat()).render(sheet, Range.parse("B1:C1")), "#,B,C\n1,6,0\n");
});

test("formats escape what needs it", () => {
  assert.equal(new CsvFormat().table(["a", "b,c"], [['x"y', "z"], ["1\n2", ""]]), 'a,"b,c"\n"x""y",z\n"1\n2",\n');
  assert.equal(new MarkdownFormat().table(["a|b"], [["c"]]), "| a\\|b |\n| --- |\n| c |\n");
});

test("a new format works with every report", () => {
  const sheet = sample();
  const range = Range.parse("A1:B1");
  assert.equal(new ValuesReport(new Tsv()).render(sheet, range), "#\tA\tB\n1\t2\t6\n");
  assert.equal(new FormulasReport(new Tsv()).render(sheet, range), "#\tA\tB\n1\t2\t=A1*3\n");
});

test("structure: reports hold a format", () => {
  const base = Object.getPrototypeOf(ValuesReport);
  assert.ok(base !== Function.prototype && base === Object.getPrototypeOf(FormulasReport), "ValuesReport and FormulasReport should extend a shared Report class");
  assert.ok(Object.hasOwn(base.prototype, "render"), "render belongs to the shared Report");
  assert.ok(!Object.hasOwn(ValuesReport.prototype, "render") && !Object.hasOwn(FormulasReport.prototype, "render"), "each report only says what a cell shows");
  assert.match(classBody(code("report.ts"), base.name), /\bFormat\b/, "the shared Report should hold the Format it writes through");
});

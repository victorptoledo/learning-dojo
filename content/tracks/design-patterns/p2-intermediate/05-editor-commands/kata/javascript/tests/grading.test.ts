import assert from "node:assert/strict";
import { test } from "node:test";
import type { Command } from "../command.ts";
import { Delete, Insert, Macro, ReplaceAll } from "../commands.ts";
import type { Document } from "../document.ts";
import { Editor } from "../editor.ts";
import { EditorError } from "../errors.ts";
import { TextEditor } from "../textEditor.ts";
import { classBody, code } from "./support.ts";

/** A command the grader invents: your Editor must run it without knowing it. */
class Shout implements Command {
  private before = "";
  execute(document: Document): void {
    this.before = document.text();
    document.replaceWith(this.before.toUpperCase());
  }
  undo(document: Document): void {
    document.replaceWith(this.before);
  }
  describe(): string {
    return "shout";
  }
}

test("the old API still works and gains redo", () => {
  const editor = new TextEditor();
  editor.insert(0, "one two");
  editor.replaceAll("o", "*");
  editor.undo();
  assert.equal(editor.text(), "one two");
  editor.redo();
  assert.equal(editor.text(), "*ne tw*");
  assert.deepEqual(editor.history(), ["insert 7", "replace o->*"]);
  assert.throws(() => editor.redo(), EditorError);
  assert.equal(new ReplaceAll("a", "b").describe(), "replace a->b");
});

test("undo and redo walk the history both ways", () => {
  const editor = new Editor();
  editor.run(new Insert(0, "abcdef"));
  editor.run(new Delete(1, 2));
  editor.run(new Insert(0, ">"));
  assert.equal(editor.text(), ">adef");
  editor.undo();
  editor.undo();
  assert.equal(editor.text(), "abcdef");
  assert.deepEqual(editor.history(), ["insert 6"]);
  editor.redo();
  assert.equal(editor.text(), "adef");
  editor.redo();
  assert.equal(editor.text(), ">adef");
  assert.throws(() => editor.redo(), { name: "EditorError", message: "nothing to redo" });
});

test("a new command clears the redo stack", () => {
  const editor = new Editor();
  editor.run(new Insert(0, "abc"));
  editor.undo();
  editor.run(new Insert(0, "xyz"));
  assert.throws(() => editor.redo(), EditorError);
  assert.equal(editor.text(), "xyz");
  editor.undo();
  assert.equal(editor.text(), "");
  assert.throws(() => editor.undo(), { name: "EditorError", message: "nothing to undo" });
});

test("delete puts back exactly what it removed", () => {
  const editor = new Editor();
  editor.run(new Insert(0, "keep THIS keep"));
  editor.run(new Delete(5, 5));
  assert.equal(editor.text(), "keep keep");
  editor.undo();
  assert.equal(editor.text(), "keep THIS keep");
});

test("a command that fails is not recorded", () => {
  const editor = new Editor();
  editor.run(new Insert(0, "abc"));
  assert.throws(() => editor.run(new Delete(1, 9)), RangeError);
  assert.throws(() => editor.run(new Insert(-1, "x")), RangeError);
  assert.equal(editor.text(), "abc");
  assert.deepEqual(editor.history(), ["insert 3"]);
});

test("the editor runs commands it has never heard of", () => {
  const editor = new Editor();
  editor.run(new Insert(0, "quiet"));
  editor.run(new Shout());
  assert.equal(editor.text(), "QUIET");
  assert.deepEqual(editor.history(), ["insert 5", "shout"]);
  editor.undo();
  assert.equal(editor.text(), "quiet");
});

test("a macro runs and undoes as one step", () => {
  const editor = new Editor();
  editor.run(new Insert(0, "draft"));
  editor.run(new Macro("headline", [new Insert(0, "# "), new Shout(), new Insert(7, "!")]));
  assert.equal(editor.text(), "# DRAFT!");
  assert.deepEqual(editor.history(), ["insert 5", "headline"]);
  editor.undo();
  assert.equal(editor.text(), "draft");
  editor.redo();
  assert.equal(editor.text(), "# DRAFT!");
});

test("a macro that fails halfway leaves no trace", () => {
  const editor = new Editor();
  editor.run(new Insert(0, "abc"));
  assert.throws(() => editor.run(new Macro("broken", [new Insert(0, "x"), new Shout(), new Delete(10, 1)])), RangeError);
  assert.equal(editor.text(), "abc");
  assert.deepEqual(editor.history(), ["insert 3"]);
});

test("structure: commands undo themselves and the editor keeps no copies of the text", () => {
  const implementers: [string, string][] = [["Insert", "Command"], ["Delete", "Command"], ["ReplaceAll", "Command"], ["Macro", "Command"]];
  for (const [name] of implementers) {
    assert.match(code("commands.ts"), new RegExp(`class\\s+${name}\\s+implements\\s+Command\\b`), `${name} must implement Command`);
  }
  const editor = new Editor();
  editor.run(new Insert(0, "some text"));
  editor.run(new Delete(0, 5));
  editor.undo();
  const holdsText = (value: unknown) => typeof value === "string" || (Array.isArray(value) && value.some((item) => typeof item === "string"));
  for (const [name, value] of Object.entries(editor)) {
    assert.ok(!holdsText(value), `Editor must not keep text snapshots; found ${name}`);
  }
  const body = classBody(code("editor.ts"), "Editor");
  for (const forbidden of [/\binstanceof\b/, /\bswitch\b/, /toString\(\)/]) {
    assert.doesNotMatch(body, forbidden, `Editor should only run, undo and redo commands; found ${forbidden.source}`);
  }
  assert.ok(!code("textEditor.ts").includes("snapshot"), "TextEditor should delegate to Editor");
});

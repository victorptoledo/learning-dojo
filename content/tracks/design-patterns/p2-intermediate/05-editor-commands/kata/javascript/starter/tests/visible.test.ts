// Characterisation tests: they pin today's behaviour of TextEditor, so they pass before and
// after the refactoring. Keep them green while you move the code.
import assert from "node:assert/strict";
import { test } from "node:test";
import { EditorError } from "../errors.ts";
import { TextEditor } from "../textEditor.ts";

test("edits change the text and the history", () => {
  const editor = new TextEditor();
  editor.insert(0, "hello world");
  editor.delete(5, 6);
  editor.insert(5, ", dojo");
  editor.replaceAll("o", "0");
  assert.equal(editor.text(), "hell0, d0j0");
  assert.deepEqual(editor.history(), ["insert 11", "delete 6", "insert 6", "replace o->0"]);
});

test("undo goes back one edit at a time", () => {
  const editor = new TextEditor();
  editor.insert(0, "abc");
  editor.delete(0, 1);
  editor.undo();
  assert.equal(editor.text(), "abc");
  editor.undo();
  assert.equal(editor.text(), "");
  assert.throws(() => editor.undo(), EditorError);
});

test("edits out of range are refused and not recorded", () => {
  const editor = new TextEditor();
  editor.insert(0, "abc");
  assert.throws(() => editor.insert(4, "x"), RangeError);
  assert.throws(() => editor.delete(2, 5), RangeError);
  assert.deepEqual(editor.history(), ["insert 3"]);
});

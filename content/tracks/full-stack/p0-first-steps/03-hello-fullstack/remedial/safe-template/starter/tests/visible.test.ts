import assert from "node:assert/strict";
import { test } from "node:test";
import { html } from "../template.ts";

test("a name with a tag in it", () => {
  assert.equal(html`<p>Hello ${"<b>Eve</b>"}!</p>`.text, "<p>Hello &lt;b&gt;Eve&lt;/b&gt;!</p>");
});

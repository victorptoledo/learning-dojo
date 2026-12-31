import assert from "node:assert/strict";
import { test } from "node:test";
import { Html, html, safeLink } from "../template.ts";

test("all special characters, each one once", () => {
  assert.equal(html`${`&<>"'`}`.text, "&amp;&lt;&gt;&quot;&#39;");
  assert.equal(html`${"&lt;"}`.text, "&amp;lt;");
  assert.equal(html`<a title="${'" onclick="x()'}">${0}</a>`.text, '<a title="&quot; onclick=&quot;x()">0</a>');
});

test("html in html is not escaped again", () => {
  const name = html`<b>${"A&B"}</b>`;
  assert.ok(name instanceof Html);
  assert.equal(html`<p>${name}, ${name}</p>`.text, "<p><b>A&amp;B</b>, <b>A&amp;B</b></p>");
});

test("nothing for null, undefined and booleans", () => {
  const isNew = false;
  assert.equal(html`[${null}${undefined}${isNew && html`<b>new</b>`}${true}${""}]`.text, "[]");
});

test("lists", () => {
  const names = ["Ada", "<Bob>"];
  assert.equal(html`<ul>${names.map((name) => html`<li>${name}</li>`)}</ul>`.text, "<ul><li>Ada</li><li>&lt;Bob&gt;</li></ul>");
  assert.equal(html`${["<", [1, null, ["&"]], []]}`.text, "&lt;1&amp;");
});

test("an object that only looks like html is no html", () => {
  const fake = JSON.parse('{"text":"<script>"}') as unknown as Html;
  let text = "";
  try {
    text = html`${fake}`.text;
  } catch {
    // an error is fine too
  }
  assert.ok(!text.includes("<script>"));
});

test("good links stay", () => {
  for (const url of ["https://example.com/a?b=1&c=2", "HTTP://example.com", "mailto:ada@example.com", "/shop", "/", "#top", "?page=2"]) {
    assert.equal(safeLink(url), url);
  }
  assert.equal(safeLink("  /shop \n"), "/shop");
});

test("bad links lead nowhere", () => {
  const urls = ["javascript:steal()", " JavaScript:steal()", "java\nscript:steal()", "\u0001javascript:steal()", "data:text/html,x", "//evil.example", "/\t/evil.example", "/\\evil.example", "vbscript:x", "httpsx://a", "", "shop"];
  for (const url of urls) {
    assert.equal(safeLink(url), "#", JSON.stringify(url));
  }
});

import assert from "node:assert/strict";
import { test } from "node:test";
import { readdirSync, readFileSync } from "node:fs";

const ADRS = new URL("../docs/adr/", import.meta.url);
const SECTIONS = ["Status", "Context", "Decision", "Consequences"];

test("the migration is recorded as a decision", () => {
  const [record] = readdirSync(ADRS).filter((name) => /^\d{4}-[a-z0-9-]+\.md$/.test(name)).sort();
  assert.ok(record, "add a record such as docs/adr/0001-strangle-the-pricing-engine.md");
  const text = readFileSync(new URL(record, ADRS), "utf8");
  assert.match(text, /^# \S/m, `${record} needs a title line: "# ..."`);
  const sections = new Map<string, string>();
  for (const part of text.split(/^## +/m).slice(1)) {
    const [title = "", ...body] = part.split("\n");
    sections.set(title.trim(), body.join("\n").trim());
  }
  const found = [...sections.keys()].filter((title) => SECTIONS.includes(title));
  assert.deepEqual(found, SECTIONS, `${record} needs these sections, in this order`);
  assert.match(sections.get("Status") ?? "", /^(Accepted|Proposed)/, "the status is Accepted or Proposed");
  for (const title of SECTIONS.slice(1)) {
    const words = (sections.get(title) ?? "").split(/\s+/).length;
    assert.ok(words >= 15, `the section ${title} says too little (${words} words)`);
  }
  assert.match(text, /shadow|parallel run/i, "say how the new pricing is checked against the old one");
});

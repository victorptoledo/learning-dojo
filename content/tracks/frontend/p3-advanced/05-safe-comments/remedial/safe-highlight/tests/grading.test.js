import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite, settle } from "dojo-web";

const site = await openSite();

/** The marks and the whole text for each [text, query]. */
async function mark(page, cases) {
  return page.evaluate(async (cases) => {
    const { highlight } = await import("/app.js");
    const out = document.querySelector("#out");
    return cases.map(([text, query]) => {
      out.replaceChildren(highlight(text, query));
      return { same: out.textContent === text, marks: [...out.querySelectorAll("mark")].map((one) => one.textContent), tags: out.querySelectorAll(":not(mark)").length };
    });
  }, cases);
}

test("every match, any case, and the text stays the same", async () => {
  const page = await site.open();
  assert.deepEqual(await mark(page, [["Tea, tea and TEAPOT", "tea"], ["nothing here", "tea"], ["tea", " tea "]]), [
    { same: true, marks: ["Tea", "tea", "TEA"], tags: 0 },
    { same: true, marks: [], tags: 0 },
    { same: true, marks: ["tea"], tags: 0 },
  ]);
});

test("the query is plain text", async () => {
  const page = await site.open();
  assert.deepEqual(await mark(page, [["C and C++ (new)", "c++"], ["a.b", "."], ["C and C++ (new)", "("], ["a\\b [x]", "\\b"], ["abc", ""], ["abc", "  "]]), [
    { same: true, marks: ["C++"], tags: 0 },
    { same: true, marks: ["."], tags: 0 },
    { same: true, marks: ["("], tags: 0 },
    { same: true, marks: ["\\b"], tags: 0 },
    { same: true, marks: [], tags: 0 },
    { same: true, marks: [], tags: 0 },
  ]);
});

test("neither the text nor the query can become HTML", async () => {
  const page = await site.open();
  const attack = '<img src=x onerror="window.hacked=1">';
  assert.deepEqual(await mark(page, [[`hi ${attack}`, "hi"], [attack, attack], ["a &lt;b&gt;", "&lt;"]]), [
    { same: true, marks: ["hi"], tags: 0 },
    { same: true, marks: [attack], tags: 0 },
    { same: true, marks: ["&lt;"], tags: 0 },
  ]);
  await settle(page);
  assert.equal(await page.evaluate(() => window.hacked), undefined);
});

const paths = (page, values) =>
  page.evaluate(async (values) => {
    const { returnPath } = await import("/app.js");
    return values.map(returnPath);
  }, values);

test("returnPath() keeps paths of this site", async () => {
  const page = await site.open();
  assert.deepEqual(await paths(page, ["/orders?page=2#last", "/", `${site.origin}/help`]), ["/orders?page=2#last", "/", "/help"]);
});

test("returnPath() never leaves this site", async () => {
  const page = await site.open();
  const attacks = [
    "https://evil.example/x",
    "//evil.example",
    "/\\evil.example",
    "\\\\evil.example",
    "javascript:alert(1)",
    "data:text/html,x",
    `${site.origin}.evil.example/`,
    `${site.origin.replace("//", "//user@evil.example?")}`,
    "http://[",
    "",
    null,
  ];
  assert.deepEqual(await paths(page, attacks), attacks.map(() => "/"));
});

test("readMessage() trusts one origin", async () => {
  const page = await site.open();
  const out = await page.evaluate(async () => {
    const { readMessage } = await import("/app.js");
    const read = (origin, data) => readMessage(new MessageEvent("message", { origin, data }), "https://chat.example");
    return [
      read("https://chat.example", { text: "hello" }),
      read("https://chat.example", { text: "" }),
      read("https://chat.example.evil.example", { text: "hello" }),
      read("http://chat.example", { text: "hello" }),
      read("null", { text: "hello" }),
      read("https://chat.example", { text: 5 }),
      read("https://chat.example", "hello"),
      read("https://chat.example", null),
    ];
  });
  assert.deepEqual(out, ["hello", "", null, null, null, null, null, null]);
});

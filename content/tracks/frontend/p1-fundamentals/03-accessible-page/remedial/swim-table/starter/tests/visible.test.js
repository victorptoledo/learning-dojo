import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite } from "dojo-web";

const site = await openSite();

test("the hours are in a table with a caption", async () => {
  const page = await site.open("/index.html");
  assert.equal(await page.getByRole("table", { name: "Opening hours" }).count(), 1, 'no table named "Opening hours"');
});

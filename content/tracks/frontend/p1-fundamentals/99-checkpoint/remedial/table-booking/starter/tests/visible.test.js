import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite } from "dojo-web";

const site = await openSite();

test("the four fields have their labels", async () => {
  const page = await site.open("/index.html");
  for (const label of ["Name", "Phone", "Day", "Guests"]) {
    assert.equal(await page.getByLabel(label, { exact: true }).count(), 1, `no field labelled ${label}`);
  }
});

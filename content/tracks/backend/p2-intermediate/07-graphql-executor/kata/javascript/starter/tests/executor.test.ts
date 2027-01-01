import assert from "node:assert/strict";
import { test } from "node:test";
import { library } from "./library.ts";
import { Executor } from "../executor.ts";
import { select } from "../query.ts";

test("lists book titles", async () => {
  const store = library();
  const result = await new Executor(store, 5).execute([select("books", ["title"], { first: 2 })]);
  const books = [{ title: "A Wizard of Earthsea" }, { title: "The Left Hand of Darkness" }];
  assert.deepEqual(result, { data: { books }, errors: [] });
  assert.deepEqual(store.calls, ["books 2"]);
});

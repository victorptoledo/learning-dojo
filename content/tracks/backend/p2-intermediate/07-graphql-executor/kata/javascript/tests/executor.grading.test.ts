import assert from "node:assert/strict";
import { test } from "node:test";
import { library } from "./library.ts";
import { Executor } from "../executor.ts";
import { type Field, select } from "../query.ts";
import { InMemoryStore } from "../store.ts";

/** Runs a query on a new library. `books` is the list under that key. */
async function run(query: Field[], maxDepth = 10) {
  const store = library();
  const { data, errors } = await new Executor(store, maxDepth).execute(query);
  return { data, errors, calls: store.calls, books: (data?.books ?? []) as Record<string, unknown>[] };
}

// Fields, arguments and aliases

test("books default to the first ten", async () => {
  const { books, calls } = await run([select("books", ["title", "year"])]);
  assert.equal(books.length, 5);
  assert.deepEqual(books[2], { title: "Solaris", year: 1961 });
  assert.deepEqual(calls, ["books 10"]);
});

test("ids are strings, and keys follow the selection", async () => {
  const { books } = await run([select("books", ["year", "id", "title"], { first: 1 })]);
  assert.equal(JSON.stringify(books), '[{"year":1968,"id":"10","title":"A Wizard of Earthsea"}]');
});

test("aliases rename the keys", async () => {
  const { data } = await run([select("books", [select("title", [], {}, "name")], { first: 1 }, "top")]);
  assert.deepEqual(data, { top: [{ name: "A Wizard of Earthsea" }] });
});

test("root fields run in order", async () => {
  const { data, calls } = await run([select("author", ["name"], { id: "2" }), select("books", ["id"], { first: 1 })]);
  assert.deepEqual(Object.keys(data ?? {}), ["author", "books"]);
  assert.deepEqual(calls, ["authorsByIds 2", "books 1"]);
});

// Batching

test("the authors of a list load in one call", async () => {
  const { books, calls } = await run([select("books", ["title", select("author", ["name"])])]);
  assert.deepEqual(books[2], { title: "Solaris", author: { name: "Stanisław Lem" } });
  assert.deepEqual(calls, ["books 10", "authorsByIds 1,2,9"]);
});

test("a missing author is null, without an error", async () => {
  const { books, errors } = await run([select("books", ["title", select("author", ["name"])])]);
  assert.deepEqual(books[4], { title: "A Lost Book", author: null });
  assert.deepEqual(errors, []);
});

test("every level is one call", async () => {
  const author = select("author", [select("books", ["title", select("author", ["country"])])]);
  const { books, calls } = await run([select("books", [author], { first: 3 })]);
  const write = (country: string, titles: string[]) => ({
    author: { books: titles.map((title) => ({ title, author: { country } })) },
  });
  const earthsea = write("US", ["A Wizard of Earthsea", "The Left Hand of Darkness"]);
  assert.deepEqual(books, [earthsea, earthsea, write("PL", ["Solaris", "The Cyberiad"])]);
  assert.deepEqual(calls, ["books 3", "authorsByIds 1,2", "booksByAuthorIds 1,2", "authorsByIds 1,2"]);
});

test("an empty level makes no call", async () => {
  const empty = new InMemoryStore([], []);
  const { data } = await new Executor(empty, 5).execute([select("books", [select("author", ["name"])])]);
  assert.deepEqual(data, { books: [] });
  assert.deepEqual(empty.calls, ["books 10"]);
});

// Single objects

test("a book by id, with its author", async () => {
  const { data, calls } = await run([select("book", ["title", select("author", ["name", "country"])], { id: "12" })]);
  assert.deepEqual(data, { book: { title: "Solaris", author: { name: "Stanisław Lem", country: "PL" } } });
  assert.deepEqual(calls, ["booksByIds 12", "authorsByIds 2"]);
});

test("an unknown id is null", async () => {
  const { data, errors } = await run([select("book", ["title"], { id: "99" })]);
  assert.deepEqual({ data, errors }, { data: { book: null }, errors: [] });
});

test("an id that is not a number finds nothing, without a call", async () => {
  const { data, calls } = await run([select("author", ["name"], { id: "lem" })]);
  assert.deepEqual(data, { author: null });
  assert.deepEqual(calls, []);
});

test("an author with no books and no country", async () => {
  const { data } = await run([select("author", ["name", "country", select("books", ["title"])], { id: "3" })]);
  assert.deepEqual(data, { author: { name: "Anonymous", country: null, books: [] } });
});

// Field errors

test("first out of range is a field error", async () => {
  for (const first of [0, 51]) {
    const { data, errors, calls } = await run([
      select("books", ["title"], { first }, "page"),
      select("book", ["title"], { id: "10" }),
    ]);
    assert.deepEqual(data, { page: null, book: { title: "A Wizard of Earthsea" } });
    assert.deepEqual(errors, [{ message: 'Argument "first" must be between 1 and 50.', path: ["page"] }]);
    assert.deepEqual(calls, ["booksByIds 10"]);
  }
});

test("first at the limits is fine", async () => {
  for (const first of [1, 50]) assert.deepEqual((await run([select("books", ["id"], { first })])).errors, []);
});

// Validation

test("an unknown field rejects the whole query", async () => {
  const more = select("books", [select("author", ["age"])], {}, "more");
  const { data, errors, calls } = await run([select("books", ["title"]), more]);
  const message = 'Cannot query field "age" on type "Author".';
  assert.equal(data, null);
  assert.deepEqual(errors, [{ message, path: ["more", "author", "age"] }]);
  assert.deepEqual(calls, []);
});

test("an unknown root field, whatever its name", async () => {
  for (const name of ["publishers", "constructor"]) {
    const message = `Cannot query field "${name}" on type "Query".`;
    assert.deepEqual((await run([select(name, ["name"])])).errors, [{ message, path: [name] }]);
  }
});

test("objects need a selection, and scalars must not have one", async () => {
  const { data, errors } = await run([select("books", ["author", select("title", ["length"])])]);
  assert.equal(data, null);
  assert.deepEqual(errors, [
    { message: 'Field "author" of type "Author" must have a selection of subfields.', path: ["books", "author"] },
    {
      message: 'Field "title" must not have a selection since type "String" has no subfields.',
      path: ["books", "title"],
    },
  ]);
});

test("arguments are checked", async () => {
  const { data, errors } = await run([select("book", ["title"]), select("books", ["title"], { limit: 5 })]);
  assert.equal(data, null);
  assert.deepEqual(errors, [
    { message: 'Field "book" argument "id" is required.', path: ["book"] },
    { message: 'Unknown argument "limit" on field "Query.books".', path: ["books"] },
  ]);
});

test("a query deeper than the limit is rejected", async () => {
  const query = [select("books", [select("author", [select("books", ["title"])])])];
  const { data, errors, calls } = await run(query, 3);
  assert.equal(data, null);
  assert.deepEqual(errors, [{ message: "Query depth 4 exceeds the maximum of 3.", path: [] }]);
  assert.deepEqual(calls, []);
  assert.deepEqual((await run(query, 4)).errors, []);
});

test("every problem is reported, with the depth last", async () => {
  const query = [select("books", [select("author", [select("books", ["pages"])])]), select("book", ["id"])];
  assert.deepEqual((await run(query, 2)).errors, [
    { message: 'Cannot query field "pages" on type "Book".', path: ["books", "author", "books", "pages"] },
    { message: 'Field "book" argument "id" is required.', path: ["book"] },
    { message: "Query depth 4 exceeds the maximum of 2.", path: [] },
  ]);
});

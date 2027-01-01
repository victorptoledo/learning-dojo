import type { TestContext } from "node:test";
import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { CustomerStore } from "../customers.ts";
import { type Answer, serve } from "./client.ts";

const hedy = { givenName: "Hedy", familyName: "Lamarr", emails: ["hedy@example.com"], country: "AT" };

const start = (t: TestContext) => serve(t, createApi(new CustomerStore()));

function isProblem(answer: Answer, status: number) {
  assert.equal(answer.status, status, answer.text);
  assert.match(answer.headers.get("Content-Type") ?? "", /^application\/problem\+json/);
}

// The old client keeps working (the same contract as legacyClientContract.test.ts).

test("v1 reads keep their shape", async (t) => {
  const send = await start(t);
  assert.deepEqual((await send("GET", "/customers/1")).json, {
    id: 1,
    name: "Ada Lovelace",
    email: "ada@example.com",
    phone: "+44 20 7946 0001",
    status: "ACTIVE",
  });
  assert.deepEqual((await send("GET", "/customers/2")).json, {
    id: 2,
    name: "Linus Torvalds",
    email: "linus@example.org",
    phone: "+358 9 0000 0002",
    status: "INACTIVE",
  });
  assert.equal((await send("GET", "/customers/3")).json.status, "INACTIVE");
});

test("v1 sign-ups keep working and ignore fields they do not know", async (t) => {
  const send = await start(t);
  const signup = { name: "Alan Turing", email: "alan@example.com", phone: "+44 161" };
  const { status, headers, json } = await send("POST", "/customers", { ...signup, nickname: "Prof" });
  assert.equal(status, 201);
  assert.match(headers.get("Location") ?? "", /\/customers\/4$/);
  assert.deepEqual(json, { id: 4, ...signup, status: "ACTIVE" });
  isProblem(await send("GET", "/customers/424242"), 404);
});

test("v1 sign-ups are still validated", async (t) => {
  const send = await start(t);
  isProblem(await send("POST", "/customers", { name: "", email: "a@example.com" }), 400);
  isProblem(await send("POST", "/customers", { name: "A", email: "not-an-email" }), 400);
});

test("a name without a space has an empty family name", async (t) => {
  const send = await start(t);
  assert.equal((await send("POST", "/customers", { name: "Plato", email: "p@example.com" })).json.name, "Plato");
  const { givenName, familyName } = (await send("GET", "/v2/customers/4")).json;
  assert.deepEqual([givenName, familyName], ["Plato", ""]);
});

// Version 1 announces its end.

test("v1 answers are deprecated, with a sunset and a successor", async (t) => {
  const send = await start(t);
  const read = await send("GET", "/customers/1");
  const signup = await send("POST", "/customers", { name: "Katherine Johnson", email: "kj@example.com" });
  for (const { headers, json } of [read, signup]) {
    assert.equal(headers.get("Deprecation"), "@1793491200");
    assert.equal(headers.get("Sunset"), "Tue, 01 Jun 2027 00:00:00 GMT");
    const link = headers.get("Link") ?? "";
    assert.ok(link.includes(`</v2/customers/${json.id}>; rel="successor-version"`), link);
    assert.ok(link.includes('<https://api.dojo.example/docs/migrate-to-v2>; rel="deprecation"'), link);
  }
});

test("v2 is not deprecated", async (t) => {
  const send = await start(t);
  const { status, headers } = await send("GET", "/v2/customers/1");
  assert.equal(status, 200);
  assert.equal(headers.has("Deprecation"), false);
  assert.equal(headers.has("Sunset"), false);
});

// Version 2.

test("v2 serves the new model", async (t) => {
  const send = await start(t);
  assert.deepEqual((await send("GET", "/v2/customers/2")).json, {
    id: 2,
    givenName: "Linus",
    familyName: "Torvalds",
    emails: ["linus@example.org", "lt@example.com"],
    phoneNumber: "+358 9 0000 0002",
    status: "INACTIVE",
    country: "FI",
  });
  assert.equal((await send("GET", "/v2/customers/3")).json.status, "SUSPENDED");
  isProblem(await send("GET", "/v2/customers/424242"), 404);
});

test("v2 sign-ups use the new shape", async (t) => {
  const send = await start(t);
  const { status, headers, json } = await send("POST", "/v2/customers", hedy);
  assert.equal(status, 201);
  assert.match(headers.get("Location") ?? "", /\/v2\/customers\/4$/);
  assert.deepEqual(json, { id: 4, ...hedy, phoneNumber: null, status: "ACTIVE" });
});

test("v2 sign-ups are validated", async (t) => {
  const send = await start(t);
  for (const wrong of [
    { country: undefined },
    { country: "at" },
    { country: "AUT" },
    { emails: [] },
    { emails: ["hedy@example.com", "nope"] },
    { givenName: " " },
    { familyName: undefined },
  ]) {
    isProblem(await send("POST", "/v2/customers", { ...hedy, ...wrong }), 400);
  }
});

test("one customer, two representations", async (t) => {
  const send = await start(t);
  const emails = ["margaret@example.com", "mh@example.org"];
  const margaret = { givenName: "Margaret", familyName: "Hamilton", emails, country: "US" };
  assert.equal((await send("POST", "/v2/customers", margaret)).status, 201);
  const { name, email } = (await send("GET", "/customers/4")).json;
  assert.deepEqual([name, email], ["Margaret Hamilton", "margaret@example.com"]);

  const barbara = { name: "Barbara Liskov", email: "barbara@example.com", phone: "+1 617" };
  assert.equal((await send("POST", "/customers", barbara)).status, 201);
  assert.deepEqual((await send("GET", "/v2/customers/5")).json, {
    id: 5,
    givenName: "Barbara",
    familyName: "Liskov",
    emails: ["barbara@example.com"],
    phoneNumber: "+1 617",
    status: "ACTIVE",
    country: null,
  });
});

test("each representation has its own ETag and revalidates with 304", async (t) => {
  const send = await start(t);
  const etagOf = async (path: string) => (await send("GET", path)).headers.get("ETag") ?? `no ETag at ${path}`;
  const statusWith = async (path: string, etag: string) =>
    (await send("GET", path, undefined, { "If-None-Match": etag })).status;
  const v1 = await etagOf("/customers/1");
  const v2 = await etagOf("/v2/customers/1");
  assert.notEqual(v1, v2);
  assert.equal(await statusWith("/customers/1", v1), 304);
  assert.equal(await statusWith("/v2/customers/1", v2), 304);
  assert.equal(await statusWith("/customers/1", v2), 200);
  assert.equal(await statusWith("/v2/customers/1", v1), 200);
  assert.ok((await send("POST", "/v2/customers", hedy)).headers.has("ETag"));
});

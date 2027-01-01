import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { CustomerStore } from "../customers.ts";
import { serve } from "./client.ts";

/**
 * What the mobile app (still on the first version of the API) relies on. It is a consumer contract:
 * every expectation here must keep passing, whatever the server becomes.
 */
test("reads a customer with name, email, phone and status", async (t) => {
  const send = await serve(t, createApi(new CustomerStore()));
  const { status, json } = await send("GET", "/customers/1");
  assert.equal(status, 200);
  assert.deepEqual(json, {
    id: 1,
    name: "Ada Lovelace",
    email: "ada@example.com",
    phone: "+44 20 7946 0001",
    status: "ACTIVE",
  });
});

test("the email is the primary one", async (t) => {
  const send = await serve(t, createApi(new CustomerStore()));
  assert.equal((await send("GET", "/customers/2")).json.email, "linus@example.org");
});

test("the status is one of the two values the app knows", async (t) => {
  const send = await serve(t, createApi(new CustomerStore()));
  assert.equal((await send("GET", "/customers/3")).json.status, "INACTIVE");
});

test("signs up a customer with name, email and phone", async (t) => {
  const send = await serve(t, createApi(new CustomerStore()));
  const signup = { name: "Alan Turing", email: "alan@example.com", phone: "+44 161 000 0000" };
  const { status, headers, json } = await send("POST", "/customers", signup);
  assert.equal(status, 201);
  assert.match(headers.get("Location") ?? "", /\/customers\//);
  assert.deepEqual(json, { id: 4, ...signup, status: "ACTIVE" });
});

test("a missing customer is 404", async (t) => {
  const send = await serve(t, createApi(new CustomerStore()));
  assert.equal((await send("GET", "/customers/424242")).status, 404);
});

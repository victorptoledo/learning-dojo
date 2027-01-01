import assert from "node:assert/strict";
import { test } from "node:test";
import { lint } from "../linter.ts";

/** A document that follows the guide. */
const clean = {
  openapi: "3.1.1",
  info: { title: "Orders", version: "1.4.0", contact: { email: "orders-team@example.com" } },
  security: [{ bearer: ["orders:read"] }],
  paths: {
    "/orders/{orderId}": {
      get: {
        operationId: "getOrder" as string | undefined,
        parameters: [{ name: "orderId", in: "path", required: true }],
        responses: { "200": { description: "The order" }, "404": { content: { "application/problem+json": {} } } },
      },
    },
  },
};

test("a document that follows the guide has no findings", () => {
  assert.deepEqual(lint(JSON.stringify(clean)), []);
});

test("an operation without an operationId is reported", () => {
  const document = structuredClone(clean);
  delete document.paths["/orders/{orderId}"].get.operationId;
  assert.deepEqual(lint(JSON.stringify(document)), [
    { rule: "operation-id", pointer: "/paths/~1orders~1{orderId}/get", message: "missing operationId" },
  ]);
});

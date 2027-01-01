import assert from "node:assert/strict";
import { test } from "node:test";
import { lint } from "../linter.ts";

const NO_SECURITY = "no security requirement: declare one, or security: [] for a public operation";
const PROBLEM = { "application/problem+json": { schema: { type: "object" } } };
const JSON_BODY = { "application/json": { schema: { type: "object" } } };
const LINE_ITEM = "/orders/{orderId}/line-items/{lineId}";

/** Follows the guide; every test breaks one thing. */
function clean(): any {
  return structuredClone({
    openapi: "3.2.0",
    info: { title: "Orders", version: "2.0.0", contact: { name: "Orders team", email: "orders-team@example.com" } },
    security: [{ bearer: ["orders:read"] }],
    paths: {
      "/orders": {
        get: {
          operationId: "listOrders",
          parameters: [{ name: "cursor", in: "query" }],
          responses: {
            "200": { description: "A page of orders" },
            default: { description: "An error", content: PROBLEM },
          },
        },
        post: {
          operationId: "placeOrder",
          requestBody: { content: JSON_BODY },
          responses: { "201": { description: "Placed" }, "422": { description: "Rejected", content: PROBLEM } },
        },
      },
      [LINE_ITEM]: {
        parameters: [{ name: "orderId", in: "path", required: true }],
        get: {
          operationId: "getLineItem",
          parameters: [{ name: "lineId", in: "path", required: true }],
          responses: { "2XX": { description: "The line item" }, "404": { description: "No such line item" } },
        },
      },
      "/health": {
        get: { operationId: "health", security: [], responses: { "204": { description: "Healthy" } } },
      },
    },
    components: {
      schemas: {
        Order: {
          properties: { id: { type: "string" }, createdAt: { type: "string" }, totalCents: { type: "integer" } },
        },
      },
    },
  });
}

function rename(object: Record<string, unknown>, from: string, to: string): void {
  object[to] = object[from];
  delete object[from];
}

type Expected = [rule: string, pointer: string, message: string];

function assertFindings(document: unknown, expected: Expected[]): void {
  const found = lint(JSON.stringify(document)).map(({ rule, pointer, message }) => [rule, pointer, message]);
  assert.deepEqual(found, expected);
}

test("a document that follows the guide has no findings", () => {
  assertFindings(clean(), []);
});

test("openapi must be 3.1 or 3.2", () => {
  const document = clean();
  document.openapi = "3.1.1";
  assertFindings(document, []);
  document.openapi = "3.0.3";
  assertFindings(document, [["openapi-version", "/openapi", "openapi must be 3.1.x or 3.2.x, got 3.0.3"]]);
  delete document.openapi;
  assertFindings(document, [["openapi-version", "/openapi", "openapi must be 3.1.x or 3.2.x, got nothing"]]);
});

test("the owner must be reachable", () => {
  const document = clean();
  document.info.contact.email = " ";
  assertFindings(document, [["info-contact", "/info", "info.contact.email is required"]]);
  delete document.info.contact;
  assertFindings(document, [["info-contact", "/info", "info.contact.email is required"]]);
});

test("paths are lowercase kebab-case without a trailing slash", () => {
  const document = clean();
  rename(document.paths, LINE_ITEM, "/orders/{orderId}/lineItems/{lineId}");
  rename(document.paths, "/health", "/health/");
  const lineItems = "/paths/~1orders~1{orderId}~1lineItems~1{lineId}";
  assertFindings(document, [
    ["path-kebab-case", "/paths/~1health~1", "path ends with a slash"],
    ["path-kebab-case", lineItems, "segment lineItems is not lowercase kebab-case"],
  ]);
});

test("paths do not contain verbs", () => {
  const document = clean();
  rename(document.paths, "/orders", "/get-orders");
  const message = "segment get-orders starts with the verb get: let the HTTP method say what happens";
  assertFindings(document, [["path-no-verbs", "/paths/~1get-orders", message]]);
  rename(document.paths, "/get-orders", "/addresses");
  assertFindings(document, []);
});

test("every template variable is a declared, required path parameter", () => {
  const document = clean();
  delete document.paths[LINE_ITEM].get.parameters[0].required;
  const pointer = "/paths/~1orders~1{orderId}~1line-items~1{lineId}/get";
  const message = "path parameter lineId is not declared as a required path parameter";
  assertFindings(document, [["path-params-defined", pointer, message]]);
});

test("operation ids exist and are unique", () => {
  const document = clean();
  document.paths["/orders"].post.operationId = "listOrders";
  delete document.paths["/health"].get.operationId;
  assertFindings(document, [
    ["operation-id", "/paths/~1health/get", "missing operationId"],
    ["operation-id", "/paths/~1orders/post", "duplicate operationId listOrders"],
  ]);
});

test("every operation has a success response", () => {
  const document = clean();
  rename(document.paths["/health"].get.responses, "204", "503");
  assertFindings(document, [["success-response", "/paths/~1health/get/responses", "no 2xx response"]]);
});

test("error responses with a body are problem details", () => {
  const document = clean();
  document.paths["/orders"].post.responses["422"].content = JSON_BODY;
  const message = "error responses must use application/problem+json";
  assertFindings(document, [["problem-json", "/paths/~1orders/post/responses/422", message]]);
});

test("a GET has no request body", () => {
  const document = clean();
  document.paths["/health"].get.requestBody = { content: JSON_BODY };
  const message = "a GET must not have a request body";
  assertFindings(document, [["no-get-body", "/paths/~1health/get/requestBody", message]]);
});

test("operations need security, unless they say they are public", () => {
  const document = clean();
  const expected: Expected[] = [
    ["security-defined", "/paths/~1orders/get", NO_SECURITY],
    ["security-defined", "/paths/~1orders/post", NO_SECURITY],
    ["security-defined", "/paths/~1orders~1{orderId}~1line-items~1{lineId}/get", NO_SECURITY],
  ];
  document.security = [];
  assertFindings(document, expected);
  delete document.security;
  assertFindings(document, expected);
});

test("schema properties are camelCase", () => {
  const document = clean();
  rename(document.components.schemas.Order.properties, "createdAt", "created~at");
  const pointer = "/components/schemas/Order/properties/created~0at";
  assertFindings(document, [["schema-camel-case", pointer, "property created~at is not camelCase"]]);
});

test("a legacy document gets every finding, sorted by pointer and then rule", () => {
  const legacy = {
    openapi: "3.0.3",
    info: { title: "Legacy orders", version: "1" },
    paths: {
      "/getOrders": { post: { operationId: "listOrders", responses: { "200": { description: "ok" } } } },
      "/orders/{id}/": {
        get: {
          operationId: "listOrders",
          requestBody: { content: JSON_BODY },
          responses: { "404": { description: "missing", content: JSON_BODY } },
        },
      },
      "/order_items": {
        get: { operationId: "listItems", security: [], responses: { "204": { description: "none" } } },
      },
    },
    components: { schemas: { Order: { properties: { id: {}, created_at: {}, TotalCents: {} } } } },
  };
  const order = "/paths/~1orders~1{id}~1";
  const verb = "segment getOrders starts with the verb get: let the HTTP method say what happens";
  const schema = "/components/schemas/Order/properties";
  assertFindings(legacy, [
    ["schema-camel-case", `${schema}/TotalCents`, "property TotalCents is not camelCase"],
    ["schema-camel-case", `${schema}/created_at`, "property created_at is not camelCase"],
    ["info-contact", "/info", "info.contact.email is required"],
    ["openapi-version", "/openapi", "openapi must be 3.1.x or 3.2.x, got 3.0.3"],
    ["path-kebab-case", "/paths/~1getOrders", "segment getOrders is not lowercase kebab-case"],
    ["path-no-verbs", "/paths/~1getOrders", verb],
    ["security-defined", "/paths/~1getOrders/post", NO_SECURITY],
    ["path-kebab-case", "/paths/~1order_items", "segment order_items is not lowercase kebab-case"],
    ["path-kebab-case", order, "path ends with a slash"],
    ["operation-id", `${order}/get`, "duplicate operationId listOrders"],
    ["path-params-defined", `${order}/get`, "path parameter id is not declared as a required path parameter"],
    ["security-defined", `${order}/get`, NO_SECURITY],
    ["no-get-body", `${order}/get/requestBody`, "a GET must not have a request body"],
    ["success-response", `${order}/get/responses`, "no 2xx response"],
    ["problem-json", `${order}/get/responses/404`, "error responses must use application/problem+json"],
  ]);
});

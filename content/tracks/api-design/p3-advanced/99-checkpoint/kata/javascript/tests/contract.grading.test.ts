import assert from "node:assert/strict";
import { test } from "node:test";
/** The OpenAPI contract describes what the API does. */
import { readFileSync } from "node:fs";

const root = JSON.parse(readFileSync(new URL("../openapi.json", import.meta.url), "utf8"));

/** The node itself, or what its local $ref points at. */
function deref(node: any): any {
  if (typeof node?.$ref !== "string") return node;
  const tokens = node.$ref.replace(/^#\//, "").split("/");
  const target = tokens.reduce(
    (parent: any, token: string) => parent?.[token.replaceAll("~1", "/").replaceAll("~0", "~")],
    root,
  );
  assert.ok(target, `the reference ${node.$ref} points at nothing`);
  return deref(target);
}

/** The node at this path, through references. */
function at(node: any, ...path: string[]): any {
  for (const key of path) {
    node = deref(node)?.[key];
    assert.notEqual(node, undefined, `${key} is missing in ${path.join(" > ")}`);
  }
  return deref(node);
}

const operations = [
  ["/exports", "post", "exports:write"],
  ["/exports/{exportId}", "get", "exports:read"],
] as const;

test("the contract keeps what was reviewed", () => {
  assert.match(root.openapi, /^3\.1/);
  at(root, "paths", "/exports", "post", "responses", "202", "headers", "Location");
  at(root, "paths", "/exports/{exportId}", "get", "responses", "404");
  assert.equal(at(root, "components", "securitySchemes", "partnerKey", "scheme"), "bearer");
});

test("each operation requires its scope", () => {
  for (const [path, method, scope] of operations) {
    const security = at(root, "paths", path, method, "security");
    assert.ok(
      security.some(({ partnerKey = [] }) => partnerKey.includes(scope as never)),
      `${method} ${path} must require partnerKey with the scope ${scope}`,
    );
  }
});

test("each operation documents 401, 403 and 429 as problems", () => {
  for (const [path, method] of operations) {
    const responses = at(root, "paths", path, method, "responses");
    for (const code of ["401", "403", "429"]) at(responses, code, "content", "application/problem+json");
    for (const name of ["Retry-After", "RateLimit", "RateLimit-Policy"]) at(responses, "429", "headers", name);
  }
});

test("the 202 tells clients when to poll", () => {
  at(root, "paths", "/exports", "post", "responses", "202", "headers", "Retry-After");
});

test("the webhook is part of the contract", () => {
  const webhook = at(root, "webhooks", "exportFinished", "post");
  const required = at(webhook, "parameters")
    .map(deref)
    .filter((parameter: any) => parameter.in === "header" && parameter.required === true)
    .map((parameter: any) => parameter.name.toLowerCase());
  for (const name of ["webhook-id", "webhook-timestamp", "webhook-signature"]) {
    assert.ok(required.includes(name), `the webhook must declare the required header ${name}`);
  }
  at(webhook, "requestBody", "content", "application/json");
});

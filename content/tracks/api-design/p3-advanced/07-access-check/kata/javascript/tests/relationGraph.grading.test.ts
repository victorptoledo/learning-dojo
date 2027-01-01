import assert from "node:assert/strict";
import { test } from "node:test";
import { RelationGraph } from "../relationGraph.ts";

test("owners are editors, and editors are viewers, but not the reverse", () => {
  const graph = new RelationGraph();
  graph.write("document:roadmap", "owner", "user:ana");
  graph.write("document:roadmap", "viewer", "user:carl");
  for (const relation of ["owner", "editor", "viewer"]) {
    assert.equal(graph.check("document:roadmap", relation, "user:ana"), true, relation);
  }
  assert.equal(graph.check("document:roadmap", "editor", "user:carl"), false);
  assert.equal(graph.check("document:roadmap", "viewer", "user:zoe"), false);
});

test("group members get what the group gets", () => {
  const graph = new RelationGraph();
  graph.write("group:eng", "member", "user:bob");
  graph.write("document:spec", "editor", "group:eng#member");
  assert.equal(graph.check("document:spec", "editor", "user:bob"), true);
  assert.equal(graph.check("document:spec", "viewer", "user:bob"), true);
  assert.equal(graph.check("document:spec", "owner", "user:bob"), false);
});

test("viewers of a parent folder view its documents, through nested folders", () => {
  const graph = new RelationGraph();
  graph.write("group:eng", "member", "user:bob");
  graph.write("folder:company", "viewer", "group:eng#member");
  graph.write("folder:plans", "parent", "folder:company");
  graph.write("document:roadmap", "parent", "folder:plans");
  assert.equal(graph.check("document:roadmap", "viewer", "user:bob"), true);
  assert.equal(graph.check("document:roadmap", "editor", "user:bob"), false, "parents pass on viewing only");
});

test("cycles in the data terminate", () => {
  const graph = new RelationGraph();
  graph.write("folder:a", "parent", "folder:b");
  graph.write("folder:b", "parent", "folder:a");
  graph.write("group:x", "member", "group:y#member");
  graph.write("group:y", "member", "group:x#member");
  assert.equal(graph.check("folder:a", "viewer", "user:ana"), false);
  assert.equal(graph.check("group:x", "member", "user:ana"), false);
  graph.write("folder:b", "viewer", "user:ana");
  assert.equal(graph.check("folder:a", "viewer", "user:ana"), true);
});

test("deleting a tuple revokes access", () => {
  const graph = new RelationGraph();
  graph.write("group:eng", "member", "user:bob");
  graph.write("document:spec", "viewer", "group:eng#member");
  graph.delete("group:eng", "member", "user:bob");
  graph.delete("group:other", "member", "user:bob");
  assert.equal(graph.check("document:spec", "viewer", "user:bob"), false);
});

// The sample posts every stage's tests use.
import type { Post } from "../site.ts";

export const HELLO: Post = {
  slug: "hello-world",
  title: "Hello, world",
  date: "2026-03-01",
  body: "First post.\n\nIt has two paragraphs & a <b>tag</b>.",
  tags: ["news"],
};

export const CACHING: Post = {
  slug: "caching-101",
  title: 'Caching "101"',
  date: "2026-04-12",
  body: "Cache-Control explained.",
  tags: ["http", "news"],
};

export const OLDER: Post = {
  slug: "an-older-note",
  title: "An older note",
  date: "2026-03-01",
  body: "Same day as hello.",
  tags: [],
};

export function post(changes: Partial<Post>): Post {
  return { ...HELLO, ...changes };
}

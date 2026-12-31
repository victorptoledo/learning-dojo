import assert from "node:assert/strict";
import { test } from "node:test";
import type { Post } from "../post.ts";
import { TimelineService } from "../timelineService.ts";
import { FakeClock } from "./fakeClock.ts";

const clock = new FakeClock();

/** A service where each author is followed by these users. */
function service(threshold: number, followers: Record<string, string[]> = {}, inboxSize = 100): TimelineService {
  const timelines = new TimelineService(threshold, inboxSize, clock.now);
  for (const [author, names] of Object.entries(followers)) {
    for (const name of names) timelines.follow(name, author);
  }
  return timelines;
}

function later(timelines: TimelineService, author: string): Post {
  clock.advance(1000);
  return timelines.post(author);
}

test("a normal post is pushed once per follower", () => {
  const timelines = service(10, { linus: ["ada", "grace"] });
  const post = later(timelines, "linus");
  assert.deepEqual(post, { id: 1, author: "linus", at: clock.now() });
  assert.equal(timelines.inboxWrites(), 2);
  assert.deepEqual(timelines.timeline("ada", 10), [post]);
  assert.deepEqual(timelines.timeline("grace", 10), [post]);
  assert.deepEqual(timelines.timeline("linus", 10), [], "your own posts are not in your home timeline");
});

test("a celebrity post is pulled not pushed", () => {
  const timelines = service(3, { star: Array.from({ length: 500 }, (_, i) => `fan${i}`) });
  const post = later(timelines, "star");
  assert.equal(timelines.inboxWrites(), 0, "a celebrity post must not fan out");
  assert.deepEqual(timelines.timeline("fan7", 10), [post]);
  assert.deepEqual(timelines.timeline("fan499", 10), [post]);
});

test("pushed and pulled posts are merged newest first", () => {
  const timelines = service(2, { star: ["ada", "bob"], linus: ["ada"] });
  const posts = ["linus", "star", "linus", "star"].map((author) => later(timelines, author)).reverse();
  assert.deepEqual(timelines.timeline("ada", 10), posts);
  assert.deepEqual(timelines.timeline("ada", 2), posts.slice(0, 2));
  assert.deepEqual(timelines.timeline("ada", 0), []);
});

test("posts at the same instant are ordered by id", () => {
  const timelines = service(2, { star: ["ada", "bob"], linus: ["ada"] });
  const posts = ["linus", "star", "linus"].map((author) => timelines.post(author)).reverse();
  assert.deepEqual(timelines.timeline("ada", 10), posts);
});

test("unfollowing hides pushed and pulled posts at read time", () => {
  const timelines = service(2, { star: ["ada", "bob"], linus: ["ada"] });
  later(timelines, "linus");
  later(timelines, "star");
  const writes = timelines.inboxWrites();
  timelines.unfollow("ada", "linus");
  timelines.unfollow("ada", "star");
  assert.deepEqual(timelines.timeline("ada", 10), []);
  assert.equal(timelines.inboxWrites(), writes, "unfollowing rewrites nothing");
  timelines.follow("ada", "linus");
  assert.equal(timelines.timeline("ada", 10).length, 1, "what is still in the inbox shows again");
});

test("inboxes keep only the newest posts", () => {
  const timelines = service(10, { linus: ["ada"] }, 3);
  for (let i = 0; i < 5; i++) later(timelines, "linus");
  assert.deepEqual(timelines.timeline("ada", 10).map((post) => post.id), [5, 4, 3]);
});

test("an author crossing the threshold appears once per post", () => {
  const timelines = service(3, { rising: ["ada", "bob"] });
  const before = later(timelines, "rising");
  timelines.follow("cid", "rising");
  const after = later(timelines, "rising");
  assert.equal(timelines.inboxWrites(), 2, "only the first post was pushed");
  assert.deepEqual(timelines.timeline("ada", 10), [after, before]);
  assert.deepEqual(timelines.timeline("cid", 10), [after], "cid followed after the pushed post");
  timelines.unfollow("cid", "rising");
  timelines.unfollow("bob", "rising");
  const last = later(timelines, "rising");
  assert.deepEqual(timelines.timeline("ada", 10), [last, after, before], "pulled posts stay visible");
});

test("following does not backfill pushed posts but shows pulled ones", () => {
  const timelines = service(2, { star: ["x", "y"] });
  later(timelines, "quiet");
  const starPost = later(timelines, "star");
  timelines.follow("ada", "quiet");
  timelines.follow("ada", "star");
  assert.deepEqual(timelines.timeline("ada", 10), [starPost]);
});

test("the pull reads the newest posts", () => {
  const timelines = service(1, { star: ["ada"] });
  for (let i = 0; i < 50; i++) later(timelines, "star");
  assert.deepEqual(timelines.timeline("ada", 3).map((post) => post.id), [50, 49, 48]);
});

test("invalid calls are refused", () => {
  assert.throws(() => service(0), RangeError);
  assert.throws(() => service(10, {}, 0), RangeError);
  const timelines = service(10, { linus: ["ada"] });
  assert.throws(() => timelines.follow("ada", "ada"), RangeError);
  assert.throws(() => timelines.timeline("ada", -1), RangeError);
  timelines.follow("ada", "linus");
  assert.equal(timelines.followers("linus"), 1);
  timelines.unfollow("ada", "nobody");
  assert.equal(timelines.followers("nobody"), 0);
});

import assert from "node:assert/strict";
import { test } from "node:test";
import { TimelineService } from "../timelineService.ts";
import { FakeClock } from "./fakeClock.ts";

test("a follower sees a new post", () => {
  const timelines = new TimelineService(1000, 800, new FakeClock().now);
  timelines.follow("ada", "linus");
  const post = timelines.post("linus");
  assert.deepEqual(timelines.timeline("ada", 20), [post]);
});

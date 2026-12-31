import assert from "node:assert/strict";
import { test } from "node:test";
import { buildUrl, matchUrl } from "../route.ts";

const SONG = "/albums/:albumId/songs/:songId";

test("there and back", () => {
  const url = buildUrl(SONG, { albumId: "7", songId: "back in black" });
  assert.equal(url, "/albums/7/songs/back%20in%20black");
  assert.deepEqual(matchUrl(SONG, url), { albumId: "7", songId: "back in black" });
});

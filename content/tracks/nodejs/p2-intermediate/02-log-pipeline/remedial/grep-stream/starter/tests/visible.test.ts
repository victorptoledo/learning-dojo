import assert from "node:assert/strict";
import { Readable, Writable } from "node:stream";
import { test } from "node:test";
import { grep } from "../grep.ts";

test("prints the matching lines with their numbers", async () => {
  let text = "";
  const output = new Writable({
    write(chunk, _encoding, done) {
      text += chunk;
      done();
    },
  });
  const input = Readable.from([Buffer.from("all fine\nerror: disk\nok\nerror: net\n")]);
  assert.equal(await grep(input, output, "error"), 2);
  assert.equal(text, "2: error: disk\n4: error: net\n");
});

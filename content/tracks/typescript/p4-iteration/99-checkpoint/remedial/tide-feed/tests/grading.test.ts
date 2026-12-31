import assert from "node:assert/strict";
import { test } from "node:test";
import { batches, firstAbove, records, tides } from "../tides.ts";

const bytes = (text: string) => new TextEncoder().encode(text);

/** An async source that records how much was read and whether it was closed. */
function watched<T>(items: T[]) {
  const state = { read: 0, closed: false };
  async function* source() {
    try {
      for (const item of items) {
        state.read++;
        yield item;
      }
    } finally {
      state.closed = true;
    }
  }
  return { state, source: source() };
}

test("a record can be split across chunks", async () => {
  const { source } = watched([bytes("Fa"), bytes("ro=1"), bytes(".8;La"), bytes("gos=2;")]);
  assert.deepEqual(await Array.fromAsync(records(source)), ["Faro=1.8", "Lagos=2"]);
});

test("a character can be split across chunks", async () => {
  const chunks = [...bytes("Olhão=2.1;")].map((byte) => Uint8Array.of(byte));
  assert.deepEqual(await Array.fromAsync(records(chunks)), ["Olhão=2.1"]);
});

test("empty records are skipped and the last one needs no separator", async () => {
  assert.deepEqual(await Array.fromAsync(records([bytes(";;a=1;;b=2")])), ["a=1", "b=2"]);
  assert.deepEqual(await Array.fromAsync(records([])), []);
});

test("records come as soon as they are complete", async () => {
  const { state, source } = watched([bytes("a=1;b"), bytes("=2;")]);
  const result = records(source);
  assert.equal((await result.next()).value, "a=1");
  assert.equal(state.read, 1);
  await result.return(undefined);
});

test("only well-formed tides pass", async () => {
  const texts = ["Faro=1.8", "Faro", "=2", "a=b=3", "Faro=", "Faro=high", "Faro=Infinity", "Sines=-0.2"];
  assert.deepEqual(await Array.fromAsync(tides(texts)), [
    { place: "Faro", metres: 1.8 },
    { place: "Sines", metres: -0.2 },
  ]);
});

test("batches with a shorter last one", async () => {
  assert.deepEqual(await Array.fromAsync(batches([1, 2, 3, 4, 5], 2)), [[1, 2], [3, 4], [5]]);
  assert.deepEqual(await Array.fromAsync(batches([1, 2], 2)), [[1, 2]]);
  assert.deepEqual(await Array.fromAsync(batches([], 2)), []);
});

test("a full batch does not wait for the next item", async () => {
  const { state, source } = watched([1, 2, 3]);
  const result = batches(source, 2);
  assert.deepEqual((await result.next()).value, [1, 2]);
  assert.equal(state.read, 2);
  await result.return(undefined);
});

test("a bad batch size", async () => {
  for (const size of [0, -1, 1.5, Number.NaN]) {
    await assert.rejects(Array.fromAsync(batches([1], size)), RangeError);
  }
});

test("firstAbove stops reading and closes the source", async () => {
  const { state, source } = watched([
    { place: "a", metres: 1 },
    { place: "b", metres: 3 },
    { place: "c", metres: 4 },
  ]);
  assert.deepEqual(await firstAbove(source, 2), { place: "b", metres: 3 });
  assert.deepEqual(state, { read: 2, closed: true });
});

test("firstAbove without a match", async () => {
  assert.equal(await firstAbove([{ place: "a", metres: 2 }], 2), undefined);
});

test("the whole pipeline", async () => {
  const { source } = watched([bytes("Faro=1.8;bad;Olh"), bytes("ão=2.1;Sines=3")]);
  assert.deepEqual(await Array.fromAsync(batches(tides(records(source)), 2)), [
    [{ place: "Faro", metres: 1.8 }, { place: "Olhão", metres: 2.1 }],
    [{ place: "Sines", metres: 3 }],
  ]);
});

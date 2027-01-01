import assert from "node:assert/strict";
import { test } from "node:test";
import { Autocomplete } from "../autocomplete.ts";
import { within } from "./limit.ts";
import { seeded } from "./random.ts";

type Random = (n: number) => number;

function randomWord(random: Random, length: number, alphabet: number): string {
  return String.fromCharCode(...Array.from({ length }, () => 97 + random(alphabet)));
}

function slowSuggest(words: Map<string, number>, prefix: string, k: number): string[] {
  const hits = [...words.keys()].filter((word) => word.startsWith(prefix)).sort();
  return hits.sort((a, b) => words.get(b)! - words.get(a)!).slice(0, k); // a stable sort
}

/** The distinct prefixes of all words: the nodes a pruned trie must have. */
function slowNodeCount(words: Iterable<string>): number {
  const prefixes = new Set<string>();
  for (const word of words) for (let end = 1; end <= word.length; end++) prefixes.add(word.slice(0, end));
  return prefixes.size;
}

test("random operations match a plain map", () => {
  const random = seeded(51);
  const expected = new Map<string, number>();
  const ac = new Autocomplete();
  for (let step = 0; step < 4_000; step++) {
    const word = randomWord(random, 1 + random(5), 3);
    if (random(4) === 0) {
      assert.equal(ac.remove(word), expected.delete(word), `remove ${word}`);
    } else {
      const times = 1 + random(3);
      expected.set(word, (expected.get(word) ?? 0) + times);
      ac.add(word, times);
    }
    const prefix = randomWord(random, random(4), 3);
    const k = random(5);
    const matching = [...expected.keys()].filter((other) => other.startsWith(prefix));
    assert.equal(ac.size, expected.size);
    assert.equal(ac.frequency(word), expected.get(word) ?? 0);
    assert.equal(ac.contains(word), expected.has(word));
    assert.equal(ac.countWithPrefix(prefix), matching.length, `prefix "${prefix}"`);
    assert.deepEqual(ac.suggest(prefix, k), slowSuggest(expected, prefix, k), `suggest "${prefix}" ${k}`);
    if (step % 50 === 0) assert.equal(ac.nodeCount, slowNodeCount(expected.keys()), "node count after pruning");
  }
});

test("prefixes that are words and words that are prefixes", () => {
  const ac = new Autocomplete();
  for (const word of ["car", "cart", "carton"]) ac.add(word);
  assert.equal(ac.nodeCount, 6);
  assert.equal(ac.remove("cart"), true);
  assert.equal(ac.nodeCount, 6, "carton still needs the t");
  assert.equal(ac.contains("carton"), true);
  assert.equal(ac.contains("cart"), false);
  assert.equal(ac.remove("carton"), true);
  assert.equal(ac.nodeCount, 3);
  assert.equal(ac.remove("carton"), false);
  assert.equal(ac.contains("ca"), false, "a prefix is not a word");
  assert.equal(ac.countWithPrefix(""), 1);
  assert.equal(ac.countWithPrefix("x"), 0);
  assert.deepEqual(ac.suggest("x", 3), []);
  assert.deepEqual(ac.suggest("", 10), ["car"]);
});

test("bad input is refused", () => {
  const ac = new Autocomplete();
  assert.throws(() => ac.add(""), RangeError);
  assert.throws(() => ac.add("a", 0), RangeError);
  assert.throws(() => ac.remove(""), RangeError);
  assert.throws(() => ac.suggest("a", -1), RangeError);
  assert.equal(ac.size, 0);
});

test("many words and many queries are fast", () => {
  const random = seeded(52);
  const words = Array.from({ length: 200_000 }, () => randomWord(random, 1 + random(12), 26));
  const ac = new Autocomplete();
  const top = within(8_000, () => {
    for (const word of words) ac.add(word, 1 + random(8));
    assert.ok(words.every((word) => ac.countWithPrefix(word.slice(0, 3)) > 0));
    assert.ok(words.every((word) => word.length < 6 || ac.suggest(word.slice(0, 6), 5).length > 0));
    return ac.suggest("", 3).map((word) => ac.frequency(word));
  });
  assert.equal(ac.size, new Set(words).size);
  assert.equal(top.length, 3);
  assert.deepEqual(top, top.toSorted((a, b) => b - a), "most frequent first");
});

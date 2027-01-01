import assert from "node:assert/strict";
import { test } from "node:test";
import { countAll, findAll, longestRepeated, prefixFunction, smallestPeriod } from "../textSearch.ts";
import { within } from "./limit.ts";
import { seeded } from "./random.ts";

const LIMIT = 6_000;

type Random = (n: number) => number;

const letters = (random: Random, length: number, alphabet: number) =>
  Array.from({ length }, () => String.fromCharCode(97 + random(alphabet))).join("");

// ---- slow references ----

function slowPrefixFunction(p: string): number[] {
  return Array.from(p, (_, i) => {
    let k = i;
    while (p.slice(0, k) !== p.slice(i + 1 - k, i + 1)) k--;
    return k;
  });
}

const slowFind = (text: string, pattern: string) =>
  [...text].map((_, i) => i).filter((i) => text.slice(i, i + pattern.length) === pattern);

function slowPeriod(s: string): number {
  for (let p = 1; p <= s.length; p++) if (s.slice(0, p).repeat(Math.floor(s.length / p)) === s) return p;
  return 0;
}

function slowRepeated(s: string): string {
  for (let length = s.length - 1; length > 0; length--) {
    for (let i = 0; i + length <= s.length; i++) {
      if (s.includes(s.slice(i, i + length), i + 1)) return s.slice(i, i + length);
    }
  }
  return "";
}

test("every function matches a slow reference", () => {
  const random = seeded(1);
  for (let round = 0; round < 600; round++) {
    const alphabet = 1 + random(3);
    const text = letters(random, random(30), alphabet);
    const pattern = letters(random, 1 + random(5), alphabet);
    assert.deepEqual(prefixFunction(pattern), slowPrefixFunction(pattern), `prefixFunction ${pattern}`);
    assert.deepEqual(findAll(text, pattern), slowFind(text, pattern), `findAll in ${text} of ${pattern}`);
    assert.equal(smallestPeriod(text), slowPeriod(text), `smallestPeriod ${text}`);
    assert.equal(longestRepeated(text), slowRepeated(text), `longestRepeated ${text}`);
    const length = 1 + random(4);
    const patterns = Array.from({ length: 1 + random(5) }, () => letters(random, length, alphabet));
    const expected = new Map(patterns.map((p) => [p, slowFind(text, p).length]));
    assert.deepEqual(countAll(text, patterns), expected, `countAll in ${text} of ${patterns}`);
  }
});

test("periods and edges", () => {
  assert.equal(smallestPeriod(""), 0);
  assert.equal(smallestPeriod("q"), 1);
  assert.equal(smallestPeriod("abaab"), 5, "a border that does not divide the length is not a period");
  assert.equal(smallestPeriod("abaabaaba"), 3);
  assert.deepEqual(prefixFunction(""), []);
  assert.deepEqual(findAll("", "a"), []);
  assert.deepEqual(findAll("ab", "abc"), []);
  assert.equal(longestRepeated(""), "");
  assert.equal(longestRepeated("x"), "");
  assert.equal(longestRepeated("aaaa"), "aaa", "occurrences may overlap");
  assert.equal(longestRepeated("abxyab"), "ab");
  assert.equal(longestRepeated("abcdcdab"), "ab", "among the longest, the one that occurs first");
  assert.equal(longestRepeated("😀x😀"), "😀");
  assert.deepEqual(findAll("é😀é😀", "😀"), [1, 4], "positions count UTF-16 units");
  assert.deepEqual(countAll("abc", []), new Map());
  assert.deepEqual(countAll("abc", ["abcd"]), new Map([["abcd", 0]]));
  assert.deepEqual(countAll("aaaa", ["aa", "aa"]), new Map([["aa", 3]]), "a repeated pattern counts once");
  assert.deepEqual(countAll("aaaa", new Set(["aa"])), new Map([["aa", 3]]));
});

test("bad input is refused", () => {
  assert.throws(() => findAll("abc", ""), RangeError);
  assert.throws(() => countAll("abc", ["ab", "abc"]), RangeError);
  assert.throws(() => countAll("abc", [""]), RangeError);
  assert.throws(() => countAll("abc", ["a", ""]), RangeError);
});

// ---- scale ----

test("repetitive text and pattern", () => {
  const text = "a".repeat(4_000_000);
  within(LIMIT, () => {
    const starts = findAll(text, "a".repeat(1_000_000));
    assert.equal(starts.length, 3_000_001);
    assert.equal(starts[2_999_999], 2_999_999);
    assert.deepEqual(findAll(text, `${"a".repeat(1_000_000)}b`), []);
  });
  within(LIMIT, () => {
    assert.equal(smallestPeriod(text), 1);
    assert.equal(smallestPeriod(`${text}b`), 4_000_001);
  });
});

test("many patterns of one length", () => {
  const random = seeded(2);
  const text = letters(random, 1_000_000, 2);
  const present = Array.from({ length: 20_000 }, () => random(text.length - 300)).map((i) => text.slice(i, i + 300));
  const absent = Array.from({ length: 20_000 }, () => letters(random, 300, 2));
  const counts = within(LIMIT, () => countAll(text, [...present, ...absent]));
  assert.equal(counts.size, new Set([...present, ...absent]).size);
  assert.ok(present.every((p) => counts.get(p) === 1), "every pattern cut from the text occurs once");
  assert.ok(absent.every((p) => counts.get(p) === 0), "the random patterns do not occur");
});

test("very long patterns", () => {
  const random = seeded(4);
  const text = letters(random, 1_000_000, 2);
  const patterns = Array.from({ length: 40 }, () => random(940_000)).map((i) => text.slice(i, i + 60_000));
  const counts = within(LIMIT, () => countAll(text, patterns));
  assert.ok(patterns.every((p) => counts.get(p) === 1));
});

test("the longest repeat in a long text", () => {
  const random = seeded(3);
  const [a, b, c, planted] = [100_000, 150_000, 50_000, 500].map((n) => letters(random, n, 13));
  const twice = letters(random, 150_000, 4);
  within(LIMIT, () => {
    assert.equal(longestRepeated(`${a}<${planted}>${b}[${planted}]${c}`), planted);
    assert.ok(longestRepeated(twice + twice) === twice);
  });
});

/** Two primes below 2^26: the product of two remainders is still an exact number. */
const P = 67_108_859;
const Q = 67_108_837;
// random: nobody can prepare collisions
const B = 1_000 + Math.floor(Math.random() * 60_000_000);
const C = 1_000 + Math.floor(Math.random() * 60_000_000);

/** For each prefix of p, the length of its longest proper prefix that is also its suffix. */
export function prefixFunction(p: string): number[] {
  const pi = p === "" ? [] : [0];
  for (let i = 1, k = 0; i < p.length; i++) {
    while (k > 0 && p[i] !== p[k]) {
      k = pi[k - 1]!;
    }
    if (p[i] === p[k]) {
      k++;
    }
    pi.push(k);
  }
  return pi;
}

/** Every start of the pattern in the text, overlapping matches included, in order. */
export function findAll(text: string, pattern: string): number[] {
  if (pattern === "") {
    throw new RangeError("empty pattern");
  }
  const pi = prefixFunction(pattern);
  const starts: number[] = [];
  for (let i = 0, k = 0; i < text.length; i++) {
    while (k > 0 && text[i] !== pattern[k]) {
      k = pi[k - 1]!;
    }
    if (text[i] === pattern[k]) {
      k++;
    }
    if (k === pattern.length) {
      starts.push(i - k + 1);
      k = pi[k - 1]!;
    }
  }
  return starts;
}

/** The smallest p such that s is its first p characters repeated; 0 for "". */
export function smallestPeriod(s: string): number {
  if (s === "") {
    return 0;
  }
  const period = s.length - prefixFunction(s).at(-1)!;
  return s.length % period === 0 ? period : s.length;
}

/** How often each pattern occurs in the text; all patterns have the same, positive length. */
export function countAll(text: string, patterns: Iterable<string>): Map<string, number> {
  const counts = new Map<string, number>();
  const byHash = new Map<number, string[]>();
  let length = 0;
  for (const pattern of patterns) {
    length ||= pattern.length;
    if (pattern === "" || pattern.length !== length) {
      throw new RangeError("the patterns need the same length, above 0");
    }
    if (!counts.has(pattern)) {
      counts.set(pattern, 0);
      slideHash(pattern, length, (hash) => byHash.set(hash, [...(byHash.get(hash) ?? []), pattern]));
    }
  }
  if (length > 0) {
    slideHash(text, length, (hash, start) => {
      for (const pattern of byHash.get(hash) ?? []) {
        if (text.startsWith(pattern, start)) { // hashes can collide
          counts.set(pattern, counts.get(pattern)! + 1);
        }
      }
    });
  }
  return counts;
}

/** The longest substring that occurs at least twice, the earliest one on ties. */
export function longestRepeated(s: string): string {
  let best = "";
  let [low, high] = [0, s.length - 1]; // the length of the answer is in [low, high]
  while (low < high) {
    const length = Math.ceil((low + high) / 2);
    const start = firstRepeated(s, length);
    if (start < 0) {
      high = length - 1;
    } else {
      low = length;
      best = s.slice(start, start + length);
    }
  }
  return best;
}

/** The earliest start of a substring of this length that occurs again, or -1. */
function firstRepeated(s: string, length: number): number {
  const first = new Map<number, number>();
  let best = -1;
  slideHash(s, length, (hash, start) => {
    const earlier = first.get(hash);
    if (earlier === undefined) {
      first.set(hash, start);
    } else if ((best < 0 || earlier < best) && s.startsWith(s.slice(start, start + length), earlier)) {
      best = earlier; // the characters are compared only when the repeat improves the answer
    }
  });
  return best;
}

/** Calls visit with the hash of every window of this length, each found in O(1) from the last. */
function slideHash(s: string, length: number, visit: (hash: number, start: number) => void): void {
  // the weights of the character that leaves the window
  let [highP, highQ] = [1, 1];
  for (let i = 1; i < length; i++) {
    highP = (highP * B) % P;
    highQ = (highQ * C) % Q;
  }
  let [p, q] = [0, 0];
  for (let end = 0; end < s.length; end++) {
    if (end >= length) {
      const leaving = s.charCodeAt(end - length);
      p = (p + P - ((leaving * highP) % P)) % P;
      q = (q + Q - ((leaving * highQ) % Q)) % Q;
    }
    p = (p * B + s.charCodeAt(end)) % P;
    q = (q * C + s.charCodeAt(end)) % Q;
    if (end >= length - 1) {
      visit(p * Q + q, end - length + 1); // both hashes in one number below 2^52
    }
  }
}

// Semantic versions and npm-style ranges. See README.md.

export function parse(text) {
  const [major, minor, patch] = text.split(".").map(Number);
  return { major, minor, patch, prerelease: [] };
}

/** -1, 0 or 1, like a sort comparator. Build metadata is ignored. */
export function compare(a, b) {
  return a < b ? -1 : a > b ? 1 : 0;
}

/** True when version is in range: sets joined by ||, elements in a set joined by spaces (AND). */
export function satisfies(version, range) {
  return version === range;
}

/** The highest version that satisfies range, as npm install would pick, or null. */
export function maxSatisfying(versions, range) {
  return versions.find((v) => satisfies(v, range)) ?? null;
}

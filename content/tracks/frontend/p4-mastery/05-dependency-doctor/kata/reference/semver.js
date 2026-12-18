// Semantic versions and npm-style ranges. See README.md.

const VERSION =
  /^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?(?:\+[0-9A-Za-z.-]+)?$/;

export function parse(text) {
  const m = VERSION.exec(String(text).trim().replace(/^v/, ""));
  if (!m) {
    throw new Error(`invalid version: ${text}`);
  }
  return {
    major: Number(m[1]),
    minor: Number(m[2]),
    patch: Number(m[3]),
    prerelease: m[4] ? m[4].split(".") : [],
  };
}

function compareIdentifiers(a, b) {
  const aNumeric = /^\d+$/.test(a);
  const bNumeric = /^\d+$/.test(b);
  if (aNumeric && bNumeric) {
    return Math.sign(Number(a) - Number(b));
  }
  if (aNumeric !== bNumeric) {
    return aNumeric ? -1 : 1; // numeric identifiers sort first
  }
  return a < b ? -1 : a > b ? 1 : 0;
}

function compareParsed(a, b) {
  for (const key of ["major", "minor", "patch"]) {
    if (a[key] !== b[key]) {
      return Math.sign(a[key] - b[key]);
    }
  }
  const aPre = a.prerelease;
  const bPre = b.prerelease;
  if (aPre.length === 0 || bPre.length === 0) {
    // a release sorts after its prereleases: 1.0.0-rc.1 < 1.0.0
    return aPre.length === bPre.length ? 0 : aPre.length === 0 ? 1 : -1;
  }
  for (let i = 0; i < Math.min(aPre.length, bPre.length); i++) {
    const c = compareIdentifiers(aPre[i], bPre[i]);
    if (c !== 0) {
      return c;
    }
  }
  return Math.sign(aPre.length - bPre.length);
}

/** -1, 0 or 1, like a sort comparator. Build metadata is ignored. */
export function compare(a, b) {
  return compareParsed(parse(a), parse(b));
}

const WILD = /^[xX*]$/;

/** The comparators of one range element such as ^1.2.3, ~1.2, 1.x, >=2.0.0 or 1.2.3. */
function comparators(element) {
  if (element === "*" || WILD.test(element)) {
    return [];
  }
  const m = /^(\^|~|>=|<=|>|<|=)?v?(.+)$/.exec(element);
  const op = m[1] ?? "=";
  const parts = m[2].split(".");
  const partial = parts.length < 3 || parts.slice(0, 3).some((p) => WILD.test(p));
  if (!partial) {
    const version = parse(m[2]);
    if (op === "^" || op === "~") {
      return [{ op: ">=", version }, { op: "<", version: upperBound(op, version, 3) }];
    }
    return [{ op, version }];
  }
  if (!["^", "~", "="].includes(op)) {
    throw new Error(`unsupported range: ${element}`);
  }
  const numbers = [];
  for (const p of parts.slice(0, 3)) {
    if (WILD.test(p)) {
      break;
    }
    if (!/^(0|[1-9]\d*)$/.test(p)) {
      throw new Error(`invalid range: ${element}`);
    }
    numbers.push(Number(p));
  }
  if (numbers.length === 0) {
    return [];
  }
  const [major, minor = 0] = numbers;
  const lower = { major, minor, patch: 0, prerelease: [] };
  const given = numbers.length;
  const upper = op === "^" ? upperBound("^", lower, given) : { ...lower, ...(given === 1 ? { major: major + 1, minor: 0 } : { minor: minor + 1 }) };
  return [{ op: ">=", version: lower }, { op: "<", version: upper }];
}

/** The exclusive upper bound of ^ or ~ for a version with `given` parts written. */
function upperBound(op, v, given) {
  if (op === "~") {
    return given === 1 ? { major: v.major + 1, minor: 0, patch: 0, prerelease: [] } : { major: v.major, minor: v.minor + 1, patch: 0, prerelease: [] };
  }
  if (v.major > 0 || given === 1) {
    return { major: v.major + 1, minor: 0, patch: 0, prerelease: [] };
  }
  if (v.minor > 0 || given === 2) {
    return { major: 0, minor: v.minor + 1, patch: 0, prerelease: [] };
  }
  return { major: 0, minor: 0, patch: v.patch + 1, prerelease: [] };
}

function passes(version, { op, version: bound }) {
  const c = compareParsed(version, bound);
  switch (op) {
    case ">":
      return c > 0;
    case ">=":
      return c >= 0;
    case "<":
      return c < 0;
    case "<=":
      return c <= 0;
    default:
      return c === 0;
  }
}

/** True when version is in range: sets joined by ||, elements in a set joined by spaces (AND). */
export function satisfies(version, range) {
  const v = parse(version);
  return range.split("||").some((set) => {
    const all = set.trim().split(/\s+/).filter(Boolean).flatMap(comparators);
    if (!all.every((comparator) => passes(v, comparator))) {
      return false;
    }
    if (v.prerelease.length === 0) {
      return true;
    }
    // A prerelease matches only when the set names a prerelease of the same major.minor.patch.
    return all.some(
      ({ version: b }) => b.prerelease.length > 0 && b.major === v.major && b.minor === v.minor && b.patch === v.patch,
    );
  });
}

/** The highest version that satisfies range, as npm install would pick, or null. */
export function maxSatisfying(versions, range) {
  return versions.filter((v) => satisfies(v, range)).sort(compare).at(-1) ?? null;
}

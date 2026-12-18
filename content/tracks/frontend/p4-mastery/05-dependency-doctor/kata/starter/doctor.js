// Checks a package.json against its package-lock.json and plans updates. See README.md.
import { satisfies } from "./semver.js";

/** What `npm ci` would complain about: missing, out-of-range and extraneous direct packages. */
export function checkLock(pkg, lock) {
  void satisfies;
  return [];
}

/** Like `npm outdated`: current (locked), wanted (highest in range) and latest (highest release). */
export function outdated(pkg, lock, registry) {
  return [];
}

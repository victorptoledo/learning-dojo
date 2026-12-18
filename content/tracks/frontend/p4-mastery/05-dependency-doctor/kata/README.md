# Dependency Doctor

`npm install`, `npm ci` and `npm outdated` all rest on two ideas: **semantic versions** with
**ranges**, and a **lockfile** that pins what was installed. Write both in plain JavaScript.

## `semver.js`

- `parse(text)`: `MAJOR.MINOR.PATCH`, an optional `-prerelease` (dot-separated identifiers) and
  an optional `+build` (ignored), with an optional leading `v`. No leading zeros. Returns
  `{ major, minor, patch, prerelease: [...] }`; anything else throws an `Error`.
- `compare(a, b)`: `-1`, `0` or `1`. Compare major, minor, patch numerically; a prerelease sorts
  **before** its release (`1.0.0-rc.1 < 1.0.0`); prerelease identifiers compare one by one,
  numbers numerically and before words, words in ASCII order, and a shorter list first when
  all else is equal (`alpha < alpha.1 < alpha.beta < beta < beta.2 < beta.11 < rc.1`).
- `satisfies(version, range)`: a range is one or more **sets** joined by `||`; a set is
  elements separated by spaces, all of which must hold:

| Element | Means |
| --- | --- |
| `1.2.3` or `=1.2.3` | exactly that version |
| `>1.2.3`, `>=`, `<`, `<=` | comparisons (with a full version) |
| `^1.2.3` | `>=1.2.3 <2.0.0`; for `0.x` the first non-zero part is fixed: `^0.2.3` is `<0.3.0`, `^0.0.3` is `<0.0.4` |
| `~1.2.3`, `~1.2` | `>=1.2.3 <1.3.0`, `>=1.2.0 <1.3.0` |
| `1.2.x`, `1.x`, `1.2`, `1` | the missing parts are wildcards |
| `*`, `x`, empty | any version |

  A version with a **prerelease** only satisfies a set when it satisfies every element **and**
  some element of the set itself names a prerelease of the same `major.minor.patch`. So
  `2.0.0-beta.1` is not in `^1.2.3` or `*`, but `1.0.0-beta.10` is in `^1.0.0-beta.2`.
- `maxSatisfying(versions, range)`: the highest version in range, or `null`.

## `doctor.js`

`pkg` is a parsed `package.json`; `lock` a parsed `package-lock.json` (v3: `packages` keyed by
`node_modules/<name>`, nested installs as `node_modules/a/node_modules/b`).

- `checkLock(pkg, lock)`: problems with the **direct** dependencies (`dependencies` and
  `devDependencies`), sorted by name:
  - `{ name, problem: "missing", range }` when the lock has no top-level entry for it;
  - `{ name, problem: "out-of-range", range, locked }` when the locked version is not in range;
  - `{ name, problem: "extraneous", locked }` for a top-level entry that is neither declared
    nor listed in the `dependencies` of any entry in the lock.
- `outdated(pkg, lock, registry)`: `registry` maps names to published versions. For each
  direct dependency, sorted by name: `current` (locked, or `null`), `wanted` (the highest in
  range) and `latest` (the highest **release**, prereleases excluded). Return
  `{ name, type, current, wanted, latest }` only when `current` differs from `wanted` or from
  `latest`; `type` is `"dependencies"` or `"devDependencies"`.

There are 3 tests in `tests/visible.test.js` and 19 hidden ones.

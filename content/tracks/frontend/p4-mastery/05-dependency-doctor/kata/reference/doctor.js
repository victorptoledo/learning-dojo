// Checks a package.json against its package-lock.json and plans updates. See README.md.
import { compare, maxSatisfying, parse, satisfies } from "./semver.js";

function directDependencies(pkg) {
  const out = [];
  for (const type of ["dependencies", "devDependencies"]) {
    for (const [name, range] of Object.entries(pkg[type] ?? {})) {
      out.push({ name, range, type });
    }
  }
  return out.sort((a, b) => (a.name < b.name ? -1 : a.name > b.name ? 1 : 0));
}

function lockedVersion(lock, name) {
  return lock.packages?.[`node_modules/${name}`]?.version ?? null;
}

/** What `npm ci` would complain about: missing, out-of-range and extraneous direct packages. */
export function checkLock(pkg, lock) {
  const problems = [];
  const declared = new Set();
  for (const { name, range } of directDependencies(pkg)) {
    declared.add(name);
    const locked = lockedVersion(lock, name);
    if (locked === null) {
      problems.push({ name, problem: "missing", range });
    } else if (!satisfies(locked, range)) {
      problems.push({ name, problem: "out-of-range", range, locked });
    }
  }
  const needed = new Set();
  for (const entry of Object.values(lock.packages ?? {})) {
    for (const dependency of Object.keys(entry.dependencies ?? {})) {
      needed.add(dependency);
    }
  }
  for (const [key, entry] of Object.entries(lock.packages ?? {})) {
    const m = /^node_modules\/((?:@[^/]+\/)?[^/]+)$/.exec(key);
    if (m && !declared.has(m[1]) && !needed.has(m[1])) {
      problems.push({ name: m[1], problem: "extraneous", locked: entry.version });
    }
  }
  return problems.sort((a, b) => (a.name < b.name ? -1 : a.name > b.name ? 1 : 0));
}

/** Like `npm outdated`: current (locked), wanted (highest in range) and latest (highest release). */
export function outdated(pkg, lock, registry) {
  const rows = [];
  for (const { name, range, type } of directDependencies(pkg)) {
    const versions = registry[name] ?? [];
    const current = lockedVersion(lock, name);
    const wanted = maxSatisfying(versions, range);
    const releases = versions.filter((v) => parse(v).prerelease.length === 0).sort(compare);
    const latest = releases.at(-1) ?? null;
    if (current !== wanted || current !== latest) {
      rows.push({ name, type, current, wanted, latest });
    }
  }
  return rows;
}

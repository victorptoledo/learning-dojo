import assert from "node:assert/strict";
import { describe, test } from "node:test";
import { compare, maxSatisfying, parse, satisfies } from "../semver.js";
import { checkLock, outdated } from "../doctor.js";

describe("versions", () => {
  test("parse", () => {
    assert.deepEqual(parse("1.2.3"), { major: 1, minor: 2, patch: 3, prerelease: [] });
    assert.deepEqual(parse("v2.0.0-rc.1+build.5"), { major: 2, minor: 0, patch: 0, prerelease: ["rc", "1"] });
    for (const bad of ["1.2", "01.2.3", "1.2.3.4", "a.b.c", "1.2.3-", ""]) {
      assert.throws(() => parse(bad), Error, bad);
    }
  });

  test("precedence, prereleases included", () => {
    const sorted = ["1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta", "1.0.0-beta", "1.0.0-beta.2", "1.0.0-beta.11", "1.0.0-rc.1", "1.0.0", "1.0.1", "1.10.0", "2.0.0"];
    const shuffled = [...sorted].reverse();
    assert.deepEqual(shuffled.sort(compare), sorted);
    assert.equal(compare("1.0.0+a", "1.0.0+b"), 0);
  });
});

describe("ranges", () => {
  const cases = [
    ["^1.2.3", ["1.2.3", "1.9.0"], ["1.2.2", "2.0.0", "2.0.0-beta.1"]],
    ["^0.2.3", ["0.2.3", "0.2.9"], ["0.3.0", "0.2.2"]],
    ["^0.0.3", ["0.0.3"], ["0.0.4", "0.1.0"]],
    ["~1.2.3", ["1.2.3", "1.2.99"], ["1.3.0"]],
    ["~1.2", ["1.2.0", "1.2.7"], ["1.3.0"]],
    ["1.x", ["1.0.0", "1.99.0"], ["2.0.0", "0.9.9"]],
    ["1.2.x", ["1.2.0", "1.2.5"], ["1.3.0"]],
    ["1", ["1.4.0"], ["2.0.0"]],
    ["*", ["0.0.1", "99.0.0"], ["1.0.0-beta"]],
    [">=1.2.0 <1.5.0", ["1.2.0", "1.4.9"], ["1.5.0", "1.1.9"]],
    ["1.2.3", ["1.2.3"], ["1.2.4"]],
    ["<1.0.0 || >=2.0.0", ["0.5.0", "2.1.0"], ["1.0.0", "1.5.0"]],
    ["^1.0.0-beta.2", ["1.0.0-beta.2", "1.0.0-beta.10", "1.0.0", "1.5.0"], ["1.0.0-beta.1", "1.1.0-beta.1"]],
  ];
  for (const [range, inside, outside] of cases) {
    test(range, () => {
      for (const v of inside) {
        assert.equal(satisfies(v, range), true, `${v} should satisfy ${range}`);
      }
      for (const v of outside) {
        assert.equal(satisfies(v, range), false, `${v} should not satisfy ${range}`);
      }
    });
  }

  test("maxSatisfying picks what npm install would", () => {
    const versions = ["1.0.0", "1.4.2", "1.5.0-rc.1", "2.0.0", "2.1.0-beta.1"];
    assert.equal(maxSatisfying(versions, "^1.0.0"), "1.4.2");
    assert.equal(maxSatisfying(versions, ">=1.0.0"), "2.0.0");
    assert.equal(maxSatisfying(versions, "^3.0.0"), null);
  });
});

const PKG = {
  dependencies: { react: "^19.1.0", "date-fns": "~4.1.0", "@scope/ui": "^2.0.0" },
  devDependencies: { vite: "^7.0.0", typescript: "~5.9.2" },
};

const LOCK = {
  lockfileVersion: 3,
  packages: {
    "": { name: "app" },
    "node_modules/react": { version: "19.2.0" },
    "node_modules/date-fns": { version: "4.2.0" },
    "node_modules/@scope/ui": { version: "2.3.1", dependencies: { "ui-core": "^1.0.0" } },
    "node_modules/ui-core": { version: "1.0.4" },
    "node_modules/vite": { version: "7.1.2" },
    "node_modules/left-pad": { version: "1.3.0" },
    "node_modules/vite/node_modules/esbuild": { version: "0.25.0" },
  },
};

describe("checkLock", () => {
  test("finds missing, out-of-range and extraneous packages, sorted by name", () => {
    assert.deepEqual(checkLock(PKG, LOCK), [
      { name: "date-fns", problem: "out-of-range", range: "~4.1.0", locked: "4.2.0" },
      { name: "left-pad", problem: "extraneous", locked: "1.3.0" },
      { name: "typescript", problem: "missing", range: "~5.9.2" },
    ]);
  });

  test("a consistent lock has no problems", () => {
    const pkg = { dependencies: { react: "^19.0.0" } };
    const lock = { packages: { "": {}, "node_modules/react": { version: "19.2.0" } } };
    assert.deepEqual(checkLock(pkg, lock), []);
  });
});

describe("outdated", () => {
  test("reports current, wanted and latest like npm outdated", () => {
    const registry = {
      react: ["19.1.0", "19.2.0", "19.3.1", "20.0.0-rc.1"],
      "date-fns": ["4.1.0", "4.1.3", "4.2.0"],
      "@scope/ui": ["2.3.1"],
      vite: ["7.1.2", "8.0.0"],
      typescript: ["5.9.2", "5.9.3", "6.0.1"],
    };
    assert.deepEqual(outdated(PKG, LOCK, registry), [
      { name: "date-fns", type: "dependencies", current: "4.2.0", wanted: "4.1.3", latest: "4.2.0" },
      { name: "react", type: "dependencies", current: "19.2.0", wanted: "19.3.1", latest: "19.3.1" },
      { name: "typescript", type: "devDependencies", current: null, wanted: "5.9.3", latest: "6.0.1" },
      { name: "vite", type: "devDependencies", current: "7.1.2", wanted: "7.1.2", latest: "8.0.0" },
    ]);
  });
});

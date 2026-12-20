# Package Managers, Linters and Formatters

A frontend project depends on hundreds of packages and on tools that keep its code consistent.
This lesson covers how package managers decide what to install, how lockfiles make installs
repeatable, and how linters, formatters and git hooks catch problems before review.

## Package managers

**npm** ships with Node.js; **pnpm**, **Yarn** and **Bun** are alternatives. They read
`package.json`, resolve every dependency (and theirs) from a registry, and write `node_modules`
plus a **lockfile**.

```json
{
  "name": "shop-web",
  "type": "module",
  "scripts": { "dev": "vite", "build": "vite build", "lint": "eslint .", "test": "vitest run" },
  "dependencies": { "react": "^19.2.0" },
  "devDependencies": { "vite": "^7.1.0", "eslint": "^9.30.0" },
  "packageManager": "pnpm@10.18.0",
  "engines": { "node": ">=22" }
}
```

- `dependencies` ship with the app; `devDependencies` are only for building and testing;
  `peerDependencies` say "the host must provide this" (a React component library peers on
  `react`).
- **Scripts**: `npm run build`; `npx` or `pnpm dlx` runs a package's command without installing
  it globally.
- **pnpm** stores each package once on disk and links it into projects, and its strict
  `node_modules` stops code from importing packages it did not declare ("phantom
  dependencies"). **Workspaces** (npm, pnpm, Yarn) manage several packages in one repository.
- `corepack` or the `packageManager` field pins which manager and version a project uses.

## Semantic versioning and ranges

A version is `MAJOR.MINOR.PATCH`: a **major** change breaks compatibility, a **minor** one adds
features, a **patch** fixes bugs. Prereleases (`2.0.0-rc.1`) come before their release.

| Range | Allows |
| --- | --- |
| `^1.4.2` (npm's default) | `>=1.4.2 <2.0.0`: minors and patches |
| `^0.4.2` | `>=0.4.2 <0.5.0`: before 1.0, minors may break |
| `~1.4.2` | `>=1.4.2 <1.5.0`: patches |
| `1.4.2` | exactly that |
| `>=1.4 <2 \|\| ^3` | comparators and unions |

Ranges allow updates; they do not decide what is installed. That is the lockfile's job.

## Lockfiles

`package-lock.json`, `pnpm-lock.yaml`, `yarn.lock` and `bun.lock` record the **exact** version,
source and integrity hash of every installed package, direct and transitive.

- **Commit the lockfile.** It makes installs reproducible on every machine and in CI.
- `npm ci` (or `pnpm install --frozen-lockfile`) installs exactly the lock and **fails** when it
  no longer matches `package.json`: use it in CI and Docker builds. `npm install` may update the
  lock.
- `npm outdated` shows `current` (installed), `wanted` (highest in range) and `latest`;
  `npm update` moves within ranges; a new major needs an edit to `package.json` and reading the
  changelog.
- Let a bot (Renovate, Dependabot) open small, regular update PRs that CI tests.
- **Supply-chain hygiene**: `npm audit` for known vulnerabilities, review new dependencies
  (size, maintenance, install scripts), and prefer fewer, well-kept packages. pnpm and Bun can
  block install scripts by default.

## Linters

A **linter** analyses code without running it and reports likely bugs and banned patterns.

- **ESLint** with a flat config (`eslint.config.js`) and plugins: `typescript-eslint` for typed
  rules, `eslint-plugin-react-hooks` for the rules of hooks, `eslint-plugin-jsx-a11y` for
  accessibility. Rules are `"off"`, `"warn"` or `"error"`; some have autofixes (`--fix`).
- **Stylelint** for CSS; **html-validate** for markup; type checking with `tsc --noEmit` is the
  strongest "linter" of all.
- **Biome** and **Oxlint** are fast, Rust-based alternatives that lint (and Biome formats) with
  one tool.

```js
// eslint.config.js
import js from "@eslint/js";
import tseslint from "typescript-eslint";
import reactHooks from "eslint-plugin-react-hooks";

export default tseslint.config(js.configs.recommended, tseslint.configs.recommended, {
  plugins: { "react-hooks": reactHooks },
  rules: { "react-hooks/rules-of-hooks": "error", "no-console": "warn" },
});
```

## Formatters

A **formatter** rewrites code into one canonical layout, so reviews discuss behaviour, not
spacing. **Prettier** (or Biome) with a tiny config; turn off ESLint's style rules
(`eslint-config-prettier`) so the tools do not fight. Format on save in the editor, and keep an
`.editorconfig` for indentation and line endings.

## Running them automatically

- **Editor**: format on save, lint as you type.
- **Git hooks**: Husky or Lefthook with **lint-staged** run the formatter and linter on staged
  files before each commit.
- **CI**: `npm ci`, then `lint`, `typecheck`, `test` and `build` on every pull request; fail on
  errors, never rely on hooks alone (they can be skipped).

## Summary

- `package.json` declares ranges; the lockfile pins exact versions. Commit it and use `npm ci`
  (or a frozen install) in CI.
- Caret allows minors (patches only before 1.0), tilde allows patches; majors need a deliberate
  upgrade.
- pnpm saves disk and blocks phantom dependencies; workspaces hold several packages.
- Linters (ESLint, Stylelint) find bugs; formatters (Prettier, Biome) end style debates; hooks
  and CI run both.

## Further reading

- npm Docs, "About semantic versioning": <https://docs.npmjs.com/about-semantic-versioning>
- node-semver, ranges: <https://github.com/npm/node-semver#ranges>
- npm Docs, `npm ci`: <https://docs.npmjs.com/cli/commands/npm-ci>
- pnpm, "Motivation": <https://pnpm.io/motivation>
- ESLint, "Configuration Files": <https://eslint.org/docs/latest/use/configure/configuration-files>
- Prettier, "Rationale": <https://prettier.io/docs/rationale>

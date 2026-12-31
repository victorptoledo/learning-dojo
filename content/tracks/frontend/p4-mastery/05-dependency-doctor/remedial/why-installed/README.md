# Why Is This Installed?

Practice for *Dependency Doctor*. Your project has four dependencies and 900 folders in `node_modules`. `npm why` tells you who brought each one. Write its heart
in **`why.js`**.

`lock` is a parsed `package-lock.json` (version 3). Its `packages` are keyed by path. The key `""` is your project:

```js
{
  "": { dependencies: { app: "^1.0.0" }, devDependencies: { tool: "^2.0.0" } },
  "node_modules/app": { version: "1.2.0", dependencies: { ms: "^2.0.0" } },
  "node_modules/tool": { version: "2.0.0", dependencies: { ms: "^1.0.0" } },
  "node_modules/ms": { version: "2.1.3" },
  "node_modules/tool/node_modules/ms": { version: "1.0.0" },
}
```

- **`resolve(lock, from, name)`** returns the key of the package that `from` gets when it imports `name`, or `null`. Node.js looks in the `node_modules` of the package itself,
  then in the one of the package around it, and so on up to the project: from `node_modules/tool`, first `node_modules/tool/node_modules/ms`, then `node_modules/ms`. Names
  can have a scope: `@dojo/ui` is one name.
- **`why(lock, name)`** returns every way from the project to an installed copy of `name`. A way is a list of `name@version`, from the direct dependency to the copy:
  `[["app@1.2.0", "ms@2.1.3"], ["tool@2.0.0", "ms@1.0.0"]]`.

For `why`: the project counts its `dependencies` and `devDependencies`, the packages count only their `dependencies`. Skip what is not installed. Never visit the same package twice **in one
way**, because packages can depend on each other in a circle. A way ends when it reaches `name`. Sort the ways by their text (`way.join(" > ")`).

Save a file to run the checks. Passing gives practice XP; it does not change the kata.

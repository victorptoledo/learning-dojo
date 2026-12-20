---
from: java
status: draft
concept: "Packages and code quality"
from_way: "Maven or Gradle with version ranges rarely used, a resolved dependency tree, Checkstyle, SpotBugs and Spotless."
native_way: "npm or pnpm with semver ranges and a lockfile, ESLint and Prettier."
sensei_tip: "Maven pins exact versions by default, so it rarely needs a lockfile; npm defaults to caret ranges, so the lockfile is what makes builds repeatable. Spotless is your Prettier, Checkstyle and SpotBugs your ESLint."
---

| Java | Frontend |
| --- | --- |
| `pom.xml` | `package.json` |
| Gradle lockfile | `package-lock.json` |
| `mvn dependency:tree` | `npm ls` |
| Checkstyle, SpotBugs | ESLint |
| Spotless | Prettier |

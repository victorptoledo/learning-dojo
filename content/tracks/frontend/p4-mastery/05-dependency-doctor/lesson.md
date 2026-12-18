# Dependency Doctor

The lesson covered package managers, semantic versioning, lockfiles and the quality tools that
run on every commit. This kata makes the version rules concrete: parse and order semantic
versions, decide which versions a range such as `^0.2.3` or `~1.2` accepts (prereleases
included), then check a lockfile against its `package.json` and report what is outdated, the way
`npm ci` and `npm outdated` do. Press **Enter** to create the kata folder and open it.

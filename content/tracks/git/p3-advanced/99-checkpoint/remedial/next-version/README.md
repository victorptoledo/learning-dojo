# Next Version

Practice for *Checkpoint 3*. Write `release.sh [-n] REPO`. It chooses the next version from the commits since the last
release and tags `HEAD` with it.

1. The last release is the **highest** tag named `vMAJOR.MINOR.PATCH` that is reachable from `HEAD`. Compare versions as
   versions: `v1.10.0` is higher than `v1.9.0`. Other tags (`beta`, `v2`, `v1.0.0-rc1`) do not count.
2. Look at the subjects of the commits since that tag, and take the biggest step:

| A subject | Step | From `v1.4.2` |
| --- | --- | --- |
| `type!: …` or `type(scope)!: …` | major | `v2.0.0` |
| `feat: …` or `feat(scope): …` | minor | `v1.5.0` |
| anything else | patch | `v1.4.3` |

3. Without any release so far, the version is `v0.1.0`.
4. Create an **annotated** tag with the message `Release VERSION` and print `VERSION`. With `-n` only print it.

When `HEAD` is the last release already, print `release.sh: nothing to release` on stderr and exit `1`. Not exactly one
repository: `usage: release.sh [-n] REPO` on stderr, exit `2`.

Tools: `git tag --merged HEAD --list 'v*' --sort=-v:refname`, `grep -E '^v[0-9]+\.[0-9]+\.[0-9]+$'`, `head -n 1`,
`git log --format=%s TAG..HEAD`, `IFS=. read -r major minor patch`, `git tag -a -m`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.

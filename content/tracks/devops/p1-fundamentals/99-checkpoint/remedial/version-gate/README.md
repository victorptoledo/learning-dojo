# One Version, Two Jobs

Practice for *Checkpoint 1*. Jobs run on different machines, so a variable set in one job does not exist in the next.
Write `.github/workflows/build.yml` for a small command-line tool: the first job reads its version, and the second builds
it for two systems.

| Rule | How |
| --- | --- |
| it runs on every pull request; the token is read-only (`contents: read`) | `on`, `permissions` |
| both jobs run on `ubuntu-24.04` and have a `timeout-minutes` | per job |
| both check out the code with the pinned action below and `persist-credentials: false` | `with` |
| job `version` has a step with the id `read` that runs `echo "version=$(cat VERSION)" >> "$GITHUB_OUTPUT"` | step `id` |
| job `version` exposes it as the output `version` | `outputs: { version: ${{ steps.read.outputs.version }} }` |
| job `build` starts after `version` | `needs` |
| job `build` runs once for `linux` and once for `darwin`; if one fails, the other still finishes | a matrix `os`, `fail-fast: false` |
| its last step runs `./build.sh "$TARGET" "$VERSION"`, with both values from `env` | `${{ matrix.os }}`, `${{ needs.version.outputs.version }}` |

The pin: `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1`.

Three steps carry the value: the step writes it to a file, the job publishes it, and the next job reads it through
`needs`. If one is missing, the value is empty and no error is shown.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.

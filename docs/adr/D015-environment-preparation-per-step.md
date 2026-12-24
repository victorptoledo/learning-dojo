# D015 Environment preparation per step

- **Status:** accepted
- **Date:** 2026-11-14
- **Area:** kata environments

## Context

A step should not start with a broken environment, and the learner should know what is missing and why.

## Decision

- Tracks and nodes declare `requirements`: tools (command, minimum version, install hint, update command), VS Code extensions, Docker running, runner images. Each is required or optional and says why.
- Opening a node checks them in the background. If anything is missing, the **Prepare** screen lists it: `I` installs what is safe to automate (extensions, runner images, starting Docker Desktop), `U` updates, `R` re-checks.
- `dojo doctor <track>` prints the report for a whole track.

## Consequences

- About 2 s for the first check. Installing tools stays manual.

## Alternatives considered

- One install step at the start of a track: does not follow what each step needs.
- Install everything automatically: interactive installers and uncontrolled system changes.

## Revisions

- **2026-12-24:** the commands and extensions a requirement may name are a closed list in the code ([D094](D094-closed-list-of-host-programs.md)).

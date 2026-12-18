# D023 Bash katas tested with bats on dojo-linux

- **Status:** accepted
- **Date:** 2026-11-14
- **Area:** kata environments

## Context

The Linux track needed katas and a reference distribution.

## Decision

- Katas are bash scripts. `dojo-linux` (Debian 13 slim, bash 5.2, bats-core with assert/support/file, ShellCheck) runs `bash -n`, the `.bats` tests and ShellCheck at warning level, which counts as one test per script. CRLF is stripped before the check.
- Reference distribution: Debian 13; lessons mention Fedora/RHEL where it matters. Lessons end with "Further reading" from reliable sources (man pages, GNU manuals, Wooledge, Arch Wiki and others).
- Git katas reuse this image, which also has `git`.

## Consequences

- Katas cannot test what needs root or network; systemd, firewalls and disks stay in lessons, exercises and quizzes.

## Alternatives considered

- Katas that configure the container and check its state: needs root. Ubuntu 24.04 as reference: larger image.

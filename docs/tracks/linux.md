# Linux

The operating system of the cloud, on Debian 13: the shell, files and permissions, bash scripting, text processing, processes, systemd, networking, storage, security and production operation.

- **Id:** `linux` · **Archetype:** `platform` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 26 nodes (15 lessons, 7 katas, 4 checkpoints), 5,450 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-linux` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/linux/`](../../content/tracks/linux/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | Get a Debian shell, run your first commands and meet the dojo's bash katas | 1 | 1 | none |
| P1 Fundamentals | Navigate, manage files, compose commands with pipes and control permissions | 4 | 2 | 300 XP |
| P2 Intermediate | Write robust bash scripts, process text, manage processes and run services with systemd | 4 | 2 | 350 XP |
| P3 Advanced | Networking, storage and hardening a server | 3 | 1 | 400 XP |
| P4 Mastery | Performance, the boot and the kernel, and operating Linux in production | 3 | 1 | 450 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | GUI Dependent |
| Yellow Belt | 300 | CLI Navigator |
| Green Belt | 800 | Bash Scripter |
| Purple Belt | 1500 | Process & Signal Hunter |
| Brown Belt | 2500 | Kernel & Syscall Explorer |
| Black Belt | 4000 | SysAdmin Wizard |
| Sensei | 5000 | Torvalds Disciple |

## Sidequests

4: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Duplicate finder | 3 | `linux:P1` | dojo-linux |
| N2 | Parallel job runner | 4 | `linux:P2` | dojo-linux |
| N3 | Offline account manager | 4 | `linux:P3, cyber-security:P1` | dojo-linux |
| N4 | Service supervisor (portfolio) | 5 | `linux:P4, devops:P2` | dojo-linux |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D023** Linux katas are bash scripts tested by bats and ShellCheck on `dojo-linux`; Debian 13 is the reference ([ADR](../adr/D023-bash-katas-tested-with-bats.md)).
- **D036** Linux sidequests: four themes and tests of real processes.
- **D063** Checkpoints 3 and 4 without new phases: a go-live preflight and incident triage.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.

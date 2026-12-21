# Git & GitHub

Distributed version control from the inside out: the object model and the DAG, staging and commits, branches, merge and rebase, remotes, conflicts, history rewriting and the reflog, bisect, tags, hooks, worktrees, large repositories, signing and team workflows.

- **Id:** `git` · **Archetype:** `platform` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 29 nodes (17 lessons, 8 katas, 4 checkpoints), 7,550 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-linux` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/git/`](../../content/tracks/git/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | Install and configure Git, see why version control exists and meet the dojo's git katas | 1 | 1 | none |
| P1 Fundamentals | Objects and the DAG, the staging area and commits, branches and merging, and undoing local changes | 4 | 1 | 300 XP |
| P2 Intermediate | Merge or rebase, work with remotes, resolve conflicts and rewrite history safely | 4 | 2 | 400 XP |
| P3 Advanced | Hunt bugs with bisect, cut releases with tags, automate with hooks and juggle worktrees and submodules | 4 | 2 | 450 XP |
| P4 Mastery | Large repositories, signed and secret-free history, team workflows and recovering from any mistake | 4 | 2 | 500 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Git Commit 'update' |
| Yellow Belt | 300 | Branch Creator |
| Green Belt | 800 | Conflict Resolver |
| Purple Belt | 1500 | Interactive Rebaser |
| Brown Belt | 2500 | Git Archeologist (Bisect) |
| Black Belt | 5000 | Reflog Rescuer |
| Sensei | 6500 | Git Mastermind |

## Sidequests

5: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Repository X-ray | 3 | `git:P1` | dojo-linux |
| N2 | Release from commits | 4 | `git:P2` | dojo-linux |
| N3 | History surgeon | 4 | `git:P3` | dojo-linux |
| N3 | The team's repository | 4 | `git:P3` | dojo-linux |
| N4 | Mini-git on plumbing (portfolio) | 5 | `git:P4` | dojo-linux |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D023** Linux katas are bash scripts tested by bats and ShellCheck on `dojo-linux`; Debian 13 is the reference ([ADR](../adr/D023-bash-katas-tested-with-bats.md)).
- **D039** Git sidequests: four themes, checked against Git's own plumbing.
- **D064** Checkpoints 3 and 4 without new phases: a release hotfix and a `pre-receive` hook.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.

# Computer Science Fundamentals

What happens beneath your code, from bits to whole systems: binary and floating point, logic gates, CPUs and caches, processes, scheduling and virtual memory, file systems and networks, compilers and interpreters, automata, computability, P versus NP, concurrency theory and database internals. Every lesson connects the theory to something you can see in a real program, and the katas build the machinery yourself: a float decoder, a cache simulator, a scheduler, a page table, a parser, a bytecode compiler, a regex engine and a crash-safe storage engine. Eight of them come in Java, Python, TypeScript, C# and Go; the ones about memory, files and one runtime are in Rust or Java. Data structures and algorithms have their own track.

- **Id:** `computer-science` · **Archetype:** `concept` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 30 nodes (17 lessons, 9 katas, 4 checkpoints), 6,650 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-dotnet`, `dojo-go`, `dojo-java`, `dojo-node`, `dojo-python`, `dojo-rust` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/computer-science/`](../../content/tracks/computer-science/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | The layers of abstraction of a computer, and how bits represent integers, real numbers and text | 2 | 2 | none |
| P1 Fundamentals | Logic gates, the CPU, the memory hierarchy and caches, processes, threads and scheduling | 4 | 2 | 350 XP |
| P2 Intermediate | Virtual memory, file systems, networking, and how compilers and interpreters turn text into running code | 4 | 2 | 400 XP |
| P3 Advanced | Automata and regular languages, computability, complexity classes and the theory of concurrency | 4 | 1 | 400 XP |
| P4 Mastery | How databases store and recover data, and reasoning about a whole system across its layers | 3 | 2 | 450 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Binary Curious |
| Yellow Belt | 300 | Logic Gate Thinker |
| Green Belt | 800 | Cache Line Apprentice |
| Purple Belt | 1500 | Kernel Explorer |
| Brown Belt | 2500 | Compiler Builder |
| Black Belt | 4000 | Systems Theorist |
| Sensei | 5500 | Turing Award Mind |

## Sidequests

4: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Circuit simulator | 3 | `computer-science:P1` | dojo-python |
| N2 | Packet path | 4 | `computer-science:P2` | dojo-python |
| N3 | Theory lab | 4 | `computer-science:P3` | dojo-python |
| N4 | LSM store (portfolio) | 5 | `computer-science:P4` | dojo-python |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D049** Checkpoints 3 and 4 without new phases: a model checker and a paged B+tree.
- **D079** Eight concept katas and checkpoints come in five languages; the ones in Rust and the ones about files stay in one ([ADR](../adr/D079-katas-in-several-languages.md)).
- **D083** First sidequest (N1) of the eight tracks that had none; themes that repeated a kata were swapped ([rule](../adr/D083-sidequests-never-repeat-a-kata.md)).
- **D084** Backend completed and one N2 per track; themes that repeated katas were swapped.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.

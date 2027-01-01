# Data Structures & Algorithms

The data structures and algorithmic techniques behind every library and every coding interview: Big-O and amortised cost, arrays, hashing, lists, stacks and queues, two pointers and sliding windows, sorting and binary search, recursion and backtracking, trees and heaps, graphs, union-find, tries, dynamic programming, range queries with Fenwick and segment trees, string matching with KMP and rolling hashes, greedy algorithms and bits. Each structure is tied to where the JDK and real systems use it, and practised as katas in Java, Python, TypeScript, C# or Go whose hidden tests also check the running time.

- **Id:** `datastructures-and-algorithms` · **Archetype:** `language` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 6 phases, 33 nodes (17 lessons, 11 katas, 5 checkpoints), 7,750 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-dotnet`, `dojo-go`, `dojo-java`, `dojo-node`, `dojo-python` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/datastructures-and-algorithms/`](../../content/tracks/datastructures-and-algorithms/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | Read code in Big-O, reason about amortised cost and build a growable array | 1 | 1 | none |
| P1 Fundamentals | Arrays and strings, hash tables, linked lists, stacks and queues, two pointers and sliding windows | 4 | 2 | 350 XP |
| P2 Intermediate | Sorting and binary search, recursion and backtracking, trees and heaps, and graph traversal | 4 | 2 | 400 XP |
| P3 Advanced | Shortest paths and union-find, tries, and dynamic programming from memoisation to tables | 3 | 3 | 450 XP |
| P4 Range Queries and Strings | Prefix sums, sparse tables, Fenwick and segment trees for range questions, and KMP and rolling hashes for searching text | 2 | 2 | 500 XP |
| P5 Mastery | Greedy algorithms, bit manipulation and solving a problem out loud in an interview | 3 | 1 | 550 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Array Iterator |
| Yellow Belt | 300 | LinkedList Traverser |
| Green Belt | 800 | Binary Tree Searcher |
| Purple Belt | 1500 | Graph Path Finder |
| Brown Belt | 2500 | Dynamic Programmer |
| Black Belt | 4800 | Algorithm Virtuoso |
| Sensei | 7000 | Knuth Disciple |

## Sidequests

5: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Text editor buffer | 3 | `datastructures-and-algorithms:P1` | dojo-java |
| N2 | Room scheduler | 4 | `datastructures-and-algorithms:P2` | dojo-java |
| N3 | Chat moderation | 4 | `datastructures-and-algorithms:P4` | dojo-java |
| N3 | Spell checker | 4 | `datastructures-and-algorithms:P3` | dojo-java |
| N4 | In-memory database (portfolio) | 5 | `datastructures-and-algorithms:P5` | dojo-java |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D045** DSA sidequests: four themes, with cost checked by measured operation budgets.
- **D075** Six phases: a new Range Queries and Strings phase.
- **D079** Every kata and checkpoint comes in five languages ([ADR](../adr/D079-katas-in-several-languages.md)).

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.

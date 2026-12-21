# D092 Version node template and pinned language level

- **Status:** accepted
- **Date:** 2026-12-19
- **Area:** content

## Context

[D091](D091-version-folders-in-language-tracks.md) created 18 empty version folders and said what a version covers: what its release added, what it lacks next to the newest one and how to move on from it. The same shape repeats 18 times, so the nodes of a version need a fixed template before the content is written. A version kata also has a problem the phases do not: the runner images carry the newest toolchain, so code that only works on a newer release would still pass a kata meant for an older one. Java 21 was written first as a pilot of this template.

## Decision

- **Four nodes for an older release**, in this order:
  1. `whats-new` (lesson): what the release made final over the previous folder of the track, with before and after code, and which of its features were still previews.
  2. `missing` (lesson): what became final between this release and the one the track teaches, with the release of each, and how to write the same thing on this release.
  3. A kata on the most common gap, solved without the newer feature (Java 21: windows without `Gatherers`).
  4. `upgrade-to-<next>` (lesson): moving a codebase to the next folder in small steps: build, libraries, removals and warnings, then which features to adopt first.
- **Two nodes for the release the track teaches** (Java 25, Node.js 26, Python 3.15, C++23, Rust 2024): `whats-new` since the previous folder, mapped to the phases that teach each feature, and a kata that modernises code written for the previous folder. A release newer than the track (C++26) gets `whats-new` and a lesson on what compilers support today.
- **Lessons have no bridges:** a bridge explains a concept from another language, and a version node compares releases of one language. They have a quiz of about six questions and an exercise for the review prompt, as any lesson.
- **Size:** lessons 150 XP and about 35 minutes, katas 200 XP and about 45 minutes, difficulty 3. The first node needs the phase that teaches the release's main features; every node says which lessons it relies on.
- **Facts from official sources only** (JEP pages and the JDK project pages, the Python "What's New", the Node.js changelog, the Rust edition guide, the C++ standard papers and cppreference for compiler support), linked under "Further reading".
- **Pinned language level:** a version kata declares its release where the toolchain can enforce it, and the grading uses it. `dojo-java` reads `maven.compiler.release` from the kata's `pom.xml` and compiles with `--release <n>` when it differs from the JDK, so Java 22+ syntax and API fail on a Java 21 kata. Rust katas set `edition` in `Cargo.toml`, which Cargo already enforces. `dojo-cpp` compiles with `-std=c++23` today; it will read the standard from the kata in the same way when the C++20 folder is written. The Python and Node.js images run one interpreter each, so their version katas say what not to use and their tests check behaviour only.

## Consequences

- 60 nodes for the 18 versions (four for each older release, two for the others).
- A version kata cannot pass by using a newer API in Java and Rust, and in C++ once `dojo-cpp` reads the standard.
- Java 8 and 11 katas cannot pin their release the same way: JUnit 6 needs Java 17, and the tests compile with the solution. They will need the solution compiled with `--release` on its own first; decided when those versions are written.
- `content verify-katas`, the check history and the quiz history now include version nodes, which they skipped while the folders were empty.

## Update, 2026-12-19: how each language pins its release

Written after all 18 folders were filled. The decision above stands; these are the pins as built:

- **Java:** `dojo-java` reads `maven.compiler.release`. With a pin, it compiles `src/main` alone with `--release <n>`, then the visible and grading tests against it with the JDK's own release, so Java 8 and 11 katas pin like the others while their tests use JUnit 6. The kata's `pom.xml` sets `maven.compiler.testRelease` to 17 for the same reason locally.
- **Rust:** `edition` in `Cargo.toml`.
- **Python:** `junit2cargo.py` in `dojo-python` reads `requires-python = ">=3.N"` from the kata's `pyproject.toml` and runs ruff with `--target-version py3N`. This pins the syntax (a `class Stack[T]` fails on a 3.11 kata), not the standard library, so the kata tests also check the source with `ast` for the newer API.
- **C++:** `dojo-cpp` reads `set(CMAKE_CXX_STANDARD NN)` from the kata's `CMakeLists.txt` (17, 20, 23 or 26) and compiles and runs clang-tidy with `-std=c++NN`. The standard library hides newer names in an older mode, so `std::expected` or `string::contains` fail on a C++20 kata.
- **Node.js:** no pin; `dojo-node` runs one Node.js. Tests whose names contain `structure` read the source without comments and forbid the newer API (for example `using`, `RegExp.escape`, `Temporal`, `Map.getOrInsert`). The Node.js 22 and 24 katas also pass on the real `node:22-slim` and `node:24-slim` images.
- **Modernize katas** (the release the track teaches): the starter is correct code from the previous folder, so behaviour tests pass at the start, and structure tests check that the newer features are used.

## Alternatives considered

- A free shape per version: each folder would read differently, and the gaps would be hard to compare.
- One older runtime per image (Python 3.11 to 3.15, Node.js 22 and 24): exact, but five to seven times the image size and build time.
- Bridges on version nodes: little to say from another language about the difference between two releases of this one.

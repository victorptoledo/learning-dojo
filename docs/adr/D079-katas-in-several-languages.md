# D079 Katas in several languages

- **Status:** accepted
- **Date:** 2026-11-26
- **Area:** content

## Context

Concept subjects (Design Patterns, System Design...) had katas in one language, usually Java. Learners should solve them in the language they know.

## Decision

- **Variants in the same node:** `kata` may be `{ primary, variants: { java, python, javascript, csharp, go } }`, each a full kata in `kata/<language>/`.
- **Choice:** the language picked for the track (`L`), else the bridge language, else the primary. Variants live in `<slug>.<language>` folders.
- **Completion per node:** any variant completes the node once, with the same XP.
- **Structure tests** have `structure` in their name in every language and read the learner's code with that language's tools.
- **Naive version:** each variant has a `naive/` solution that works but ignores the pattern; `verify-katas` checks it fails only structure tests.
- **C#** runs on `dojo-dotnet` (.NET 10, xUnit v3).
- **Pilot:** the 12 Design Patterns katas and checkpoints in five languages.
- **Round 1** (2026-12-31): every kata and checkpoint of System Design (13), Data Structures & Algorithms (16) and Software Architecture (12).
- **Round 2** (2027-01-01): every kata and checkpoint of API Design (12) and Backend (14). HTTP katas use what each language's developers use: Spring Boot with MockMvc, FastAPI with its `TestClient`, `node:http` behind a small given router, ASP.NET Core minimal APIs with the in-memory test server, and `net/http` with `httptest`.
- **SQL in HTTP katas** is SQLite in Python (`sqlite3`), TypeScript (`node:sqlite`) and C# (`Microsoft.Data.Sqlite`). Go has no SQL engine in its standard library, so the kata brings a small in-memory `database/sql` driver.
- **Tests that check design:** an architecture kata without a `naive/` solution needs no `structure` tests; its fitness functions are the exercise.

## Consequences

- Five times the content per kata. Practice katas stay in one language. Next round: the concept katas of Computer Science. Katas about one runtime (memory, ownership) stay in one language.

## Alternatives considered

- One node per language: duplicates XP and progress. A global language: someone may want Go here and Java there. Copy the Java design into every language: would teach Java with other syntax.

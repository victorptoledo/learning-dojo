# D010 Rosetta bridge chosen by the learner; full XP for confirmed skips

- **Status:** accepted
- **Date:** 2026-11-14
- **Area:** method

## Context

Every lesson explained its ideas "coming from Java". Learners come from different languages.

## Decision

- The learner picks the source language of the bridge and can change it at any time (`B`, languages in [D024](D024-bridges-in-five-languages.md)).
- Each node has `bridges/<language>.md`; without one, `generic.md` is shown.
- A node skipped by placement and confirmed by the Belt Exam grants its full XP.

## Consequences

- Five bridge files per lesson: 2,425 bridge files for 819 lessons today. Every new lesson costs six texts, and every bridge needs review before the lesson is `reviewed`.

## Alternatives considered

- Always from Java. Half or no XP for skipped nodes.

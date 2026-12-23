# D003 Four track archetypes

- **Status:** accepted (revised 2026-12-18)
- **Date:** 2026-11-14
- **Area:** method

## Context

Phase 1 of every track was meant to cover types and loops, which makes no sense for AWS, Docker or System Design.

## Decision

Every track declares an `archetype`, which sets how its phases are written and checked:

| Archetype | Tracks | Checked by |
|---|---|---|
| `language` | rust, go, java, python, typescript, cpp, nodejs, sql, datastructures-and-algorithms | the language's tests |
| `platform` | docker, kubernetes, linux, git, aws, postgresql, spring-boot, observability | verification scripts |
| `concept` | system-design, software-architect, design-patterns, api-design, computer-science, prompt-engineering, networking | quizzes and katas, often in Java or in five languages |
| `role` | backend, frontend, full-stack, devops, ai-engineer, data-engineer, cyber-security, react | their own katas and cross-track sidequests |

The number of phases and the checkpoints follow [D046](D046-variable-phases-with-a-checkpoint-each.md).

## Consequences

- One phase template per archetype keeps tracks consistent.
- The archetype is a label in the manifest and in the UI. The engine does not change behaviour by archetype.

## Alternatives considered

- The same template for every track: forces artificial content. No archetype: loses consistency.

## Revisions

- 2026-12-18: the original decision said `role` tracks would compose nodes from other tracks through skills and save about a third of the writing. That was never built: role tracks have their own nodes. Whether to build composition is an open backlog item.

# D022 Review prompts for the learner's own AI

- **Status:** accepted
- **Date:** 2026-11-14
- **Area:** AI

## Context

There is no AI integration. Every task should still have a ready prompt to ask an AI for feedback.

## Decision

- Every finished lesson has a written exercise (`exercise` in `node.yaml`: a task and 2 to 6 criteria).
- `A` on a lesson creates `ANSWER.md` in the workspace; once the answer is written, `A` builds a prompt with task, criteria and answer. `A` on a started kata builds a code review prompt with the statement, the last check result and the files to attach.
- The prompt is saved to `<workspace>/.dojo/prompts/<node id>.md` and copied to the clipboard.
- It is feedback only: it never changes progress or XP.

## Consequences

- No API key and no install. Review quality depends on the AI the learner picks.
- This is the project's AI strategy: the AI layer of [D005](D005-deterministic-grading.md) and [D011](D011-local-ai-reviewer-with-ollama.md) are not built.

## Alternatives considered

- A file only: more steps. Several open questions per lesson: more content. Counting the review toward progress: the AI's answer cannot be verified.

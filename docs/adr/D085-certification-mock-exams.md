# D085 Certification mock exams with a pass mark

- **Status:** accepted
- **Date:** 2026-12-11
- **Area:** content

## Context

A friend of the maintainer will study for AI-900/AI-901, AZ-900 and DP-900. The dojo had quizzes, placement and interviews, but no timed exam.

## Decision

- `X` in the track view opens a mock exam, outside progress.
- Exams live in `content/exams/<id>.yaml` (`exam.schema.json`): domains weighted as in the official study guide, four-option questions with explanations, `questions_per_exam`, `duration_minutes` and `pass_score` (700 of 1000).
- Questions are drawn by domain weight, timed, and can be revisited. Score, per-domain results and explanations appear only at the end.
- The score is the share of correct answers on a 0 to 1000 scale, an estimate: the real scale is not public. Questions are original; no real exam question is reproduced.

## Consequences

- The banks (375 questions) were drafted by a local model. A review on 2026-12-18 found 4 explanations that contradicted the answer key. Exam files have no `status` field yet; until a person checks the facts, the banks count as drafts ([D086](D086-reviewed-means-human-reviewed.md)).
- 2026-12-18: AI-900 removed (retired by Microsoft), five exams added and the pass mark follows each certification; see [D088](D088-which-certifications-get-a-mock-exam.md).

## Alternatives considered

- Reuse the placement format: adaptive, no timer, no pass mark.
- Full certification tracks first: the maintainer asked for the exams first.

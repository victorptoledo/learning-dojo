# AI Engineer

Build products on top of language models: how LLMs work, calling model APIs, structured output, tool calling and agents, embeddings, RAG, evaluation, guardrails, cost, latency, observability and fine-tuning trade-offs. Katas in Python against a fake, offline model. Take Python through Intermediate first; prompt-writing technique lives in the Prompt Engineering track.

- **Id:** `ai-engineer` · **Archetype:** `role` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 28 nodes (15 lessons, 9 katas, 4 checkpoints), 7,800 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-python` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/ai-engineer/`](../../content/tracks/ai-engineer/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | What the role does, how a model turns tokens into text, and a first context-budget kata | 2 | 1 | none |
| P1 Fundamentals | Model APIs, streaming, structured output, embeddings and vector search | 3 | 3 | 300 XP |
| P2 Intermediate | RAG, tool calling and agents, and evaluation that catches regressions | 3 | 2 | 400 XP |
| P3 Advanced | Guardrails and safety, cost and latency, observability | 3 | 2 | 450 XP |
| P4 Mastery | Fine-tuning trade-offs, serving open models and owning AI features in production | 4 | 1 | 500 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Token Counter |
| Yellow Belt | 300 | API Integrator |
| Green Belt | 800 | Retrieval Builder |
| Purple Belt | 1500 | Agent Wrangler |
| Brown Belt | 2500 | Evaluation Engineer |
| Black Belt | 5000 | Production AI Engineer |
| Sensei | 7000 | AI Systems Architect |

## Sidequests

4: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Ticket classifier | 3 | `ai-engineer:P1` | dojo-python |
| N2 | Hybrid search | 4 | `ai-engineer:P2` | dojo-python |
| N3 | Assistant in production (portfolio) | 4 | `ai-engineer:P3` | dojo-python |
| N4 | Model migration | 5 | `ai-engineer:P4` | dojo-python |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D069** Checkpoints 3 and 4 without new phases: a refunds copilot and a model migration.
- **D083** First sidequest (N1) of the eight tracks that had none; themes that repeated a kata were swapped ([rule](../adr/D083-sidequests-never-repeat-a-kata.md)).
- **D084** Backend completed and one N2 per track; themes that repeated katas were swapped.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.

# Prompt Engineering

Writing prompts that work and keep working: how models read text, clear instructions, system prompts, few-shot examples, structured output, chaining, reasoning, prompts for tools, long context, prompt injection, evaluation, context engineering for agents, metaprompting and versioning. Katas build and check prompts in Python, offline.

- **Id:** `prompt-engineering` · **Archetype:** `concept` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 6 phases, 31 nodes (16 lessons, 10 katas, 5 checkpoints), 7,250 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-python` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/prompt-engineering/`](../../content/tracks/prompt-engineering/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | How a model reads a prompt, the parts of a good prompt, and the dojo's prompt katas | 2 | 2 | none |
| P1 Fundamentals | Clear instructions and context, system prompts, few-shot examples and structured output | 4 | 1 | 300 XP |
| P2 Intermediate | Decomposition and chaining, reasoning prompts and prompts for tool use | 3 | 3 | 350 XP |
| P3 Advanced | Long context, prompt injection and its defences, and evaluating prompts | 3 | 2 | 400 XP |
| P4 Context Engineering | Managing an agent's context over many turns, sub-agent briefs, and prompts that write and improve prompts | 2 | 1 | 450 XP |
| P5 Mastery | Eval harnesses, versioning prompts and running prompts in production | 2 | 1 | 500 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Chatter |
| Yellow Belt | 300 | System Prompt Crafter |
| Green Belt | 800 | Few-Shot Tuner |
| Purple Belt | 1500 | Chain-of-Thought Master |
| Brown Belt | 2500 | Structured Output Engineer |
| Black Belt | 5000 | Metaprompt Architect |
| Sensei | 6500 | Prompt Grandmaster |

## Sidequests

5: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Prompt kit | 3 | `prompt-engineering:P1` | dojo-python |
| N2 | Router and votes | 4 | `prompt-engineering:P2` | dojo-python |
| N3 | Document digest | 4 | `prompt-engineering:P3` | dojo-python |
| N3 | Long-term memory for an assistant | 4 | `prompt-engineering:P4` | dojo-python |
| N4 | Agent harness (portfolio) | 5 | `prompt-engineering:P5` | dojo-python |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D070** Six phases: a new Context Engineering phase.
- **D083** First sidequest (N1) of the eight tracks that had none; themes that repeated a kata were swapped ([rule](../adr/D083-sidequests-never-repeat-a-kata.md)).
- **D084** Backend completed and one N2 per track; themes that repeated katas were swapped.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.

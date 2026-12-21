# React Developer

React 19 with TypeScript as it is written today: components and JSX, props and state, hooks, effects and refs, forms, custom hooks, context and reducers, data fetching, routing, reconciliation and performance, state management, testing with Testing Library, accessibility, Suspense and transitions, Server Components and frameworks.

- **Id:** `react` · **Archetype:** `role` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 29 nodes (18 lessons, 7 katas, 4 checkpoints), 5,200 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-react` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/react/`](../../content/tracks/react/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | Create a React 19 project with Vite and TypeScript, write a first component and meet the dojo's React katas | 1 | 1 | none |
| P1 Fundamentals | JSX and components, props and state, events and lists, effects and refs, and forms | 5 | 1 | 300 XP |
| P2 Intermediate | Custom hooks, context and reducers, data fetching without races, and routing | 5 | 2 | 350 XP |
| P3 Advanced | Reconciliation, performance, state management at scale, testing and accessibility | 4 | 2 | 400 XP |
| P4 Mastery | Suspense and transitions, Server Components and frameworks, and React in production | 3 | 1 | 450 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | useState Novice |
| Yellow Belt | 300 | Component Modularizer |
| Green Belt | 800 | Custom Hook Crafter |
| Purple Belt | 1500 | Context & Memo Tuner |
| Brown Belt | 2500 | Fiber & Suspense Pro |
| Black Belt | 3500 | RSC & Server Component Architect |
| Sensei | 4500 | React Grandmaster |

## Sidequests

4: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Bill splitter | 3 | `react:P1` | dojo-react |
| N2 | Movie search | 4 | `react:P2, api-design:P1` | dojo-react |
| N3 | Accessible kanban board | 4 | `react:P3, frontend:P2` | dojo-react |
| N4 | Help desk (portfolio) | 5 | `react:P4, frontend:P3` | dojo-react |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D037** React sidequests: four themes, tested only through the rendered interface.
- **D060** Checkpoints 3 and 4 without new phases: an issue tracker and a comment thread.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.

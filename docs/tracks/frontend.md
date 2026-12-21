# Frontend Developer

The web platform without a framework: semantic HTML and accessibility, the CSS cascade and modern layout, the DOM and events, forms, fetch and browser storage, rendering and Core Web Vitals, browser security (XSS, CSP, CORS), build tools, testing, web components and running a frontend in production.

- **Id:** `frontend` · **Archetype:** `role` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 29 nodes (17 lessons, 8 katas, 4 checkpoints), 6,450 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-web` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/frontend/`](../../content/tracks/frontend/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | How a page gets from a URL to the screen, the DevTools, and the dojo's browser-checked katas | 1 | 1 | none |
| P1 Fundamentals | Semantic HTML, accessibility, the cascade and box model, flexbox, grid and responsive design | 4 | 2 | 300 XP |
| P2 Intermediate | The DOM and events, forms and validation, fetch and async code, browser storage and client state | 4 | 2 | 400 XP |
| P3 Advanced | The rendering pipeline, Core Web Vitals, browser security (XSS, CSP, CORS, cookies) and build tools | 4 | 2 | 450 XP |
| P4 Mastery | Testing frontends, web components and architecture, and running a frontend in production | 4 | 1 | 500 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | HTML Styler |
| Yellow Belt | 300 | DOM Manipulator |
| Green Belt | 800 | Layout Craftsman |
| Purple Belt | 1500 | Event Wrangler |
| Brown Belt | 2500 | Web Performance Ninja |
| Black Belt | 4000 | Platform Guardian |
| Sensei | 5500 | Frontend Grandmaster |

## Sidequests

4: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Printable resume | 3 | `frontend:P1` | dojo-web |
| N2 | Trip expenses | 4 | `frontend:P2` | dojo-web |
| N3 | Review wall | 4 | `frontend:P3` | dojo-web |
| N4 | Feedback widget (portfolio) | 5 | `frontend:P4` | dojo-web |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D061** Checkpoints 3 and 4 without new phases: a product page and the cart on launch day.
- **D083** First sidequest (N1) of the eight tracks that had none; themes that repeated a kata were swapped ([rule](../adr/D083-sidequests-never-repeat-a-kata.md)).

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.

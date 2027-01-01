# API Design

Design HTTP APIs that clients can trust: HTTP semantics and status codes, resources and URLs, problem details (RFC 9457), pagination, versioning without breaking clients, idempotency keys, ETags and conditional requests, API keys and OAuth scopes, rate limits, OpenAPI as a contract, gRPC and GraphQL trade-offs, webhooks and API governance. Every kata comes in Java (Spring Boot), Python (FastAPI), TypeScript (node:http), C# (ASP.NET Core) and Go (net/http).

- **Id:** `api-design` · **Archetype:** `concept` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 30 nodes (18 lessons, 8 katas, 4 checkpoints), 7,300 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-dotnet`, `dojo-go`, `dojo-java`, `dojo-node`, `dojo-python` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/api-design/`](../../content/tracks/api-design/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | What an API contract is, and the HTTP semantics every design builds on | 3 | 1 | none |
| P1 Fundamentals | Resources, URLs, errors as problem details and paginated collections | 4 | 2 | 400 XP |
| P2 Intermediate | Cursors, versioning, idempotency and conditional requests: APIs that survive change and retries | 3 | 3 | 450 XP |
| P3 Advanced | Auth and scopes, rate limits, OpenAPI contracts, other API styles and async APIs | 6 | 1 | 500 XP |
| P4 Mastery | Governance, design review and what breaks APIs in production | 2 | 1 | 550 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Endpoint Maker |
| Yellow Belt | 300 | Status Code Purist |
| Green Belt | 800 | Problem Detailer |
| Purple Belt | 1500 | Contract Keeper |
| Brown Belt | 2500 | API Governance Architect |
| Black Belt | 4000 | Contract Design Titan |
| Sensei | 6500 | API Mastermind |

## Sidequests

4: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Route linter | 3 | `api-design:P1` | dojo-java |
| N2 | Polite client | 4 | `api-design:P2` | dojo-java |
| N3 | Webhook relay (portfolio) | 4 | `api-design:P3` | dojo-java |
| N4 | API lifecycle | 5 | `api-design:P4` | dojo-java |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D051** Checkpoints 3 and 4 without new phases: an exports API and the incidents of a billing API.
- **D079** Every kata and checkpoint comes in five languages ([ADR](../adr/D079-katas-in-several-languages.md)).
- **D083** First sidequest (N1) of the eight tracks that had none; themes that repeated a kata were swapped ([rule](../adr/D083-sidequests-never-repeat-a-kata.md)).
- **D084** Backend completed and one N2 per track; themes that repeated katas were swapped.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.

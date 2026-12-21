# SQL & Relational Databases

The language of data, in standard SQL with PostgreSQL 19 as the reference engine: the relational model, queries and joins, NULL, aggregation, subqueries, CTEs, window functions, DML, constraints, normalisation, indexes and plans, transactions, JSON and the anti-patterns to avoid, with notes on MySQL, SQL Server and SQLite.

- **Id:** `sql` · **Archetype:** `language` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 30 nodes (18 lessons, 8 katas, 4 checkpoints), 6,900 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-sql` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/sql/`](../../content/tracks/sql/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | Get a PostgreSQL to talk to, run your first queries and meet the dojo's SQL katas | 1 | 1 | none |
| P1 Fundamentals | Tables and types, SELECT, NULL, joins, aggregation and changing data | 6 | 1 | 300 XP |
| P2 Intermediate | Subqueries, CTEs and views, window functions, constraints and schema design | 5 | 2 | 400 XP |
| P3 Advanced | Indexes and query plans, transactions and isolation, and JSON in SQL | 4 | 3 | 450 XP |
| P4 Mastery | The anti-patterns that hurt in production and SQL inside real applications | 2 | 1 | 500 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Select Star |
| Yellow Belt | 300 | Join Harmonizer |
| Green Belt | 800 | Aggregate & Group Master |
| Purple Belt | 1500 | Window Function Magician |
| Brown Belt | 2500 | Recursive CTE Sorcerer |
| Black Belt | 4000 | ACID & Query Optimization Titan |
| Sensei | 6000 | SQL Grandmaster |

## Sidequests

4: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Football league | 3 | `sql:P1` | dojo-sql |
| N2 | Bill of materials | 4 | `sql:P2` | dojo-sql |
| N3 | Fast catalog | 4 | `sql:P3` | dojo-sql |
| N4 | Seat booking (portfolio) | 5 | `sql:P4` | dojo-sql |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D033** SQL sidequests: buffer budgets and race tests with real sessions.
- **D054** Checkpoints 3 and 4 without new phases: stock reservations and legacy billing.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.

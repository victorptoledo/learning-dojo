# PostgreSQL

PostgreSQL 19 from the inside, after the SQL track: the catalog and psql, its own types, MVCC, VACUUM and HOT updates, configuration, the planner and EXPLAIN ANALYZE, locks, JSONB and full-text search, PL/pgSQL and triggers, every index type, partitioning, roles and row-level security, extensions and connection pooling, WAL and replication, backups and point-in-time recovery, monitoring, tuning and incidents.

- **Id:** `postgresql` · **Archetype:** `platform` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 27 nodes (16 lessons, 7 katas, 4 checkpoints), 7,550 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-sql` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/postgresql/`](../../content/tracks/postgresql/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | How a PostgreSQL cluster is built, psql, and asking the system catalogs about the database | 1 | 1 | none |
| P1 Fundamentals | PostgreSQL's own types, MVCC, VACUUM and HOT updates, and configuration | 4 | 1 | 400 XP |
| P2 Intermediate | The planner and EXPLAIN ANALYZE, locks, JSONB and full-text search, PL/pgSQL and triggers | 4 | 2 | 450 XP |
| P3 Advanced | Every index type, partitioning, roles and row-level security, extensions and connection pooling | 4 | 2 | 500 XP |
| P4 Mastery | WAL and replication, backups and recovery, monitoring and tuning, and handling incidents | 3 | 1 | 550 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Elephant Keeper |
| Yellow Belt | 300 | Catalog Reader |
| Green Belt | 800 | Vacuum Tamer |
| Purple Belt | 1500 | Query Plan Whisperer |
| Brown Belt | 2500 | MVCC & Lock Specialist |
| Black Belt | 5000 | Database Reliability Titan |
| Sensei | 7500 | Postgres Grandmaster |

## Sidequests

5: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Price book | 3 | `postgresql:P1` | dojo-sql |
| N2 | Job queue | 4 | `postgresql:P2` | dojo-sql |
| N3 | Database on call | 4 | `postgresql:P4` | dojo-sql |
| N3 | Property search | 4 | `postgresql:P3` | dojo-sql |
| N4 | Ledger (portfolio) | 5 | `postgresql:P4` | dojo-sql |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D040** PostgreSQL sidequests: four themes, tested with real sessions.
- **D072** Checkpoints 3 and 4 without new phases: a clinic network and disaster recovery.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.

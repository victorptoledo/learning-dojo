# Data Engineer

The data engineer role from the ground up: batch pipelines, dimensional modelling, incremental and idempotent loads, slowly changing dimensions, CDC, data quality, orchestration, Parquet lakes and lakehouses, streaming with Kafka, Spark, lineage and governance, practised in SQL and Python. Take the SQL & Relational Databases and Python tracks first; Docker & Containers helps.

- **Id:** `data-engineer` · **Archetype:** `role` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 31 nodes (18 lessons, 9 katas, 4 checkpoints), 9,500 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-data`, `dojo-python`, `dojo-sql` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/data-engineer/`](../../content/tracks/data-engineer/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | What a data engineer does, the data lifecycle, and a first pipeline from CSV to SQLite | 1 | 1 | none |
| P1 Fundamentals | ETL and ELT, dimensional modelling, file formats and idempotent incremental loads | 4 | 2 | 400 XP |
| P2 Intermediate | History with slowly changing dimensions, CDC, data quality and orchestrated, backfillable pipelines | 4 | 2 | 450 XP |
| P3 Advanced | Warehouses and lakehouses, Parquet and partitioning, streaming with Kafka, and Spark | 4 | 2 | 500 XP |
| P4 Mastery | Lineage and governance, reliable data products, and leading a data platform | 5 | 2 | 550 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | SQL Querier |
| Yellow Belt | 300 | ETL Scripter |
| Green Belt | 800 | Pipeline Builder |
| Purple Belt | 1500 | Data Lakehouse Architect |
| Brown Belt | 2500 | Distributed Spark Specialist |
| Black Belt | 5000 | Big Data Titan |
| Sensei | 8000 | Data Engineering Grandmaster |

## Sidequests

4: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Daily sales pipeline | 3 | `data-engineer:P1, python:P1, sql:P1` | dojo-python, dojo-sql |
| N2 | CDC replica | 4 | `data-engineer:P2` | dojo-python |
| N3 | Mini Spark | 4 | `data-engineer:P3` | dojo-python |
| N4 | Asset platform (portfolio) | 5 | `data-engineer:P4` | dojo-python |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D071** Checkpoints 3 and 4 without new phases: a lakehouse table and a governed data product.
- **D080** First cross-track sidequest: the daily sales pipeline (N1; Python and PostgreSQL).
- **D084** Backend completed and one N2 per track; themes that repeated katas were swapped.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.

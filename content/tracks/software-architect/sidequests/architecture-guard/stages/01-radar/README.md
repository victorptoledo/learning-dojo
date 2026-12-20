Governance that scales does not approve every choice; it says which technologies are encouraged
and which are on the way out, and checks that automatically. Write `Radar`, a technology radar in
Thoughtworks' format: rings `ADOPT`, `TRIAL`, `ASSESS` and `HOLD`, published edition after
edition.

**`publish(edition, blips)`** adds an edition (`"2026-11"`). Editions only move forward: one that
is not after the last is an `IllegalArgumentException` (`edition 2026-11 is not after 2026-11`).
Every rule below is checked on every blip, and all the problems are joined by `; ` into one
`IllegalArgumentException`, in the order of the blips. An edition with any problem changes
nothing.

| Rule | Problem |
| --- | --- |
| a name appears once | `Deno: listed twice` |
| `HOLD` gives a reason | `Mongo: HOLD needs a reason` |
| a new blip does not enter at `ADOPT` | `Rust: new entries start at TRIAL or below` |
| a blip moves toward `ADOPT` one ring at a time (it can drop to any ring) | `Bun: cannot go from ASSESS to ADOPT in one edition` |

| Member | Returns |
| --- | --- |
| `ring(technology)` | its ring in the latest edition; `null` if it is not there, or no edition exists |
| `movements()` | what changed from the edition before to the latest, by name: `Kafka: TRIAL -> ADOPT`, `new: Valkey (TRIAL)`, `gone: Ant` |
| `check(usages, exceptions)` | the findings, sorted, for what projects use (below) |

Each `Usage(project, technology)` is checked against the latest edition, unless `exceptions`
holds `"project:technology"` (an ADR that accepted it):

- not on the radar: `search uses Ant (not on the radar)`;
- on `HOLD`: `billing uses Struts (HOLD: end of life)`, with the blip's reason;
- on `ASSESS`: `search uses Bun (ASSESS: spikes only)`;
- on `TRIAL` in more than `MAX_TRIALS` (3) different projects: `Deno is on TRIAL in 4 projects
  (at most 3)`, once for the technology.

> [!NOTE]
> A radar is advice with teeth: the paved road is `ADOPT`, `TRIAL` is limited on purpose so that
> what is learned is shared, and `HOLD` is how a platform retires something without a ban.

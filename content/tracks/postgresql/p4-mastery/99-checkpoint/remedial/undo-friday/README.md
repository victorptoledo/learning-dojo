# Undo Friday

Practice for the *Final Exam*. On Friday 2026-12-04 at 17:05 UTC somebody ran
`DELETE FROM members WHERE city = 'Porto'` on the wrong server. `fixture/01_friday.sql` creates:

```text
backups          (label, finished_at; NULL when it failed)
replicas         (name, sent_lsn pg_lsn, replay_lsn pg_lsn; NULL when it is disconnected)
members, fees    (fees.member_id → members ON DELETE CASCADE)
restored.members, restored.fees        -- a copy restored to 17:04
```

| File | Kind | Task |
| --- | --- | --- |
| `pick_backup.sql` | query | The `label` of the backup to start from: the newest one that **finished before** 2026-12-04 17:04 UTC |
| `lag.sql` | query | Each replica: `name`, `behind_mb` (`sent_lsn - replay_lsn` in MB of 1024² bytes, rounded to whole numbers; NULL when it is disconnected), most behind first, NULLs last, then by name |
| `undo.sql` | statements | Bring back the members from Porto that are missing, and their fees, with the **same ids**. A row that exists now stays as it is. A second run changes nothing |

- `ORDER BY behind_mb DESC` puts NULLs **first**; say `NULLS LAST`.
- `members.id` and `fees.id` are `GENERATED ALWAYS AS IDENTITY`: writing an id yourself needs
  `INSERT INTO ... OVERRIDING SYSTEM VALUE`. `ON CONFLICT (id) DO NOTHING` skips the rows that exist.
- Insert the parents before the children. Only the fees of the members from Porto went missing by accident; the
  other missing fee was cancelled on purpose.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.

use dojo_core::StoreError;
use rusqlite::Connection;
use std::path::{Path, PathBuf};

/// Schema versions, applied in order and tracked with `PRAGMA user_version`.
/// Never edit a released step: add a new one.
const MIGRATIONS: &[&str] = &[
    // 1: settings and the append-only progress event log.
    "CREATE TABLE settings (
         key   TEXT PRIMARY KEY,
         value TEXT NOT NULL
     );
     CREATE TABLE event (
         id          INTEGER PRIMARY KEY AUTOINCREMENT,
         kind        TEXT    NOT NULL CHECK (kind IN ('node_completed', 'node_reset')),
         track_id    TEXT    NOT NULL,
         node_id     TEXT    NOT NULL,
         xp          INTEGER NOT NULL CHECK (xp >= 0),
         occurred_on TEXT    NOT NULL,
         recorded_at TEXT    NOT NULL
     );
     CREATE INDEX event_by_node ON event (track_id, node_id);",
    // 2: history of kata check runs (attempts).
    "CREATE TABLE check_run (
         id           INTEGER PRIMARY KEY AUTOINCREMENT,
         track_id     TEXT    NOT NULL,
         node_id      TEXT    NOT NULL,
         outcome      TEXT    NOT NULL
                      CHECK (outcome IN ('passed', 'tests_failed', 'compile_error', 'timed_out')),
         passed_tests INTEGER NOT NULL CHECK (passed_tests >= 0),
         total_tests  INTEGER NOT NULL CHECK (total_tests >= passed_tests),
         duration_ms  INTEGER NOT NULL CHECK (duration_ms >= 0),
         ran_at       TEXT    NOT NULL
     );
     CREATE INDEX check_run_by_node ON check_run (track_id, node_id, id);",
    // 3: lesson quiz attempts.
    "CREATE TABLE quiz_attempt (
         id       INTEGER PRIMARY KEY AUTOINCREMENT,
         track_id TEXT    NOT NULL,
         node_id  TEXT    NOT NULL,
         correct  INTEGER NOT NULL CHECK (correct >= 0),
         total    INTEGER NOT NULL CHECK (total >= correct),
         passed   INTEGER NOT NULL CHECK (passed IN (0, 1)),
         taken_at TEXT    NOT NULL
     );
     CREATE INDEX quiz_attempt_by_node ON quiz_attempt (track_id, node_id, id);",
    // 4: placement events. SQLite cannot change a CHECK, so the event table is rebuilt.
    "CREATE TABLE event_v4 (
         id          INTEGER PRIMARY KEY AUTOINCREMENT,
         kind        TEXT    NOT NULL CHECK (kind IN ('node_completed', 'node_reset',
                         'node_placed_out', 'belt_exam_assigned', 'placement_revoked')),
         track_id    TEXT    NOT NULL,
         node_id     TEXT    NOT NULL,
         xp          INTEGER NOT NULL CHECK (xp >= 0),
         occurred_on TEXT    NOT NULL,
         recorded_at TEXT    NOT NULL
     );
     INSERT INTO event_v4 (id, kind, track_id, node_id, xp, occurred_on, recorded_at)
         SELECT id, kind, track_id, node_id, xp, occurred_on, recorded_at FROM event;
     DROP TABLE event;
     ALTER TABLE event_v4 RENAME TO event;
     CREATE INDEX event_by_node ON event (track_id, node_id);",
    // 5: hint and spaced review events, with the columns they need.
    "CREATE TABLE event_v5 (
         id          INTEGER PRIMARY KEY AUTOINCREMENT,
         kind        TEXT    NOT NULL CHECK (kind IN ('node_completed', 'node_reset',
                         'node_placed_out', 'belt_exam_assigned', 'placement_revoked',
                         'hint_revealed', 'review_answered')),
         track_id    TEXT    NOT NULL,
         node_id     TEXT    NOT NULL,
         xp          INTEGER NOT NULL CHECK (xp >= 0),
         occurred_on TEXT    NOT NULL,
         recorded_at TEXT    NOT NULL,
         hint_level  INTEGER CHECK (hint_level >= 1),
         question_id TEXT,
         correct     INTEGER CHECK (correct IN (0, 1))
     );
     INSERT INTO event_v5 (id, kind, track_id, node_id, xp, occurred_on, recorded_at)
         SELECT id, kind, track_id, node_id, xp, occurred_on, recorded_at FROM event;
     DROP TABLE event;
     ALTER TABLE event_v5 RENAME TO event;
     CREATE INDEX event_by_node ON event (track_id, node_id);",
    // 6: practice (remedial) kata completions. node_id holds the practice kata id.
    "CREATE TABLE event_v6 (
         id          INTEGER PRIMARY KEY AUTOINCREMENT,
         kind        TEXT    NOT NULL CHECK (kind IN ('node_completed', 'node_reset',
                         'node_placed_out', 'belt_exam_assigned', 'placement_revoked',
                         'hint_revealed', 'review_answered', 'practice_completed')),
         track_id    TEXT    NOT NULL,
         node_id     TEXT    NOT NULL,
         xp          INTEGER NOT NULL CHECK (xp >= 0),
         occurred_on TEXT    NOT NULL,
         recorded_at TEXT    NOT NULL,
         hint_level  INTEGER CHECK (hint_level >= 1),
         question_id TEXT,
         correct     INTEGER CHECK (correct IN (0, 1))
     );
     INSERT INTO event_v6 (id, kind, track_id, node_id, xp, occurred_on, recorded_at,
                           hint_level, question_id, correct)
         SELECT id, kind, track_id, node_id, xp, occurred_on, recorded_at,
                hint_level, question_id, correct FROM event;
     DROP TABLE event;
     ALTER TABLE event_v6 RENAME TO event;
     CREATE INDEX event_by_node ON event (track_id, node_id);",
    // 7: sidequest stages passed. node_id holds the stage id.
    "CREATE TABLE event_v7 (
         id          INTEGER PRIMARY KEY AUTOINCREMENT,
         kind        TEXT    NOT NULL CHECK (kind IN ('node_completed', 'node_reset',
                         'node_placed_out', 'belt_exam_assigned', 'placement_revoked',
                         'hint_revealed', 'review_answered', 'practice_completed',
                         'sidequest_stage_passed')),
         track_id    TEXT    NOT NULL,
         node_id     TEXT    NOT NULL,
         xp          INTEGER NOT NULL CHECK (xp >= 0),
         occurred_on TEXT    NOT NULL,
         recorded_at TEXT    NOT NULL,
         hint_level  INTEGER CHECK (hint_level >= 1),
         question_id TEXT,
         correct     INTEGER CHECK (correct IN (0, 1))
     );
     INSERT INTO event_v7 (id, kind, track_id, node_id, xp, occurred_on, recorded_at,
                           hint_level, question_id, correct)
         SELECT id, kind, track_id, node_id, xp, occurred_on, recorded_at,
                hint_level, question_id, correct FROM event;
     DROP TABLE event;
     ALTER TABLE event_v7 RENAME TO event;
     CREATE INDEX event_by_node ON event (track_id, node_id);",
];

/// Brings the database to the newest schema. `path` is its file, if it has one: a copy of
/// it is kept next to it before an existing database changes.
pub fn apply(connection: &mut Connection, path: Option<&Path>) -> Result<(), StoreError> {
    let current: u32 = connection.query_row("PRAGMA user_version", [], |row| row.get(0))?;
    let newest = MIGRATIONS.len() as u32;
    if current > newest {
        return Err(format!(
            "your progress was saved by a newer dojo (database version {current}, this dojo knows up to {newest}). Update the dojo to open it; nothing was changed."
        )
        .into());
    }
    if let Some(path) = path
        && (1..newest).contains(&current)
    {
        back_up(connection, &backup_path(path, current))?;
    }
    for (version, sql) in (1u32..).zip(MIGRATIONS).skip(current as usize) {
        let transaction = connection.transaction()?;
        transaction.execute_batch(sql)?;
        transaction.pragma_update(None, "user_version", version)?;
        transaction.commit()?;
    }
    Ok(())
}

/// `dojo.db` at version 6 is kept as `dojo.db.v6.bak`.
fn backup_path(path: &Path, version: u32) -> PathBuf {
    let name = path.file_name().unwrap_or_default().to_string_lossy();
    path.with_file_name(format!("{name}.v{version}.bak"))
}

/// Writes a copy of the database. It is written under another name first, so a backup that
/// exists is always whole; one left by an earlier try at the same migration is replaced.
fn back_up(connection: &Connection, backup: &Path) -> Result<(), StoreError> {
    let partial = backup.with_extension("partial");
    if partial.exists() {
        std::fs::remove_file(&partial)?;
    }
    connection
        .execute("VACUUM INTO ?1", [partial.to_string_lossy()])
        .map_err(|error| format!("cannot back up the progress database: {error}"))?;
    std::fs::rename(&partial, backup)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A database file at `version`, with one completed node.
    fn database_at(path: &Path, version: usize) {
        let connection = Connection::open(path).unwrap();
        for sql in &MIGRATIONS[..version] {
            connection.execute_batch(sql).unwrap();
        }
        connection
            .pragma_update(None, "user_version", version as u32)
            .unwrap();
        connection
            .execute(
                "INSERT INTO event (kind, track_id, node_id, xp, occurred_on, recorded_at)
                 VALUES ('node_completed', 'rust', 'rust.p0.setup', 10, '2026-01-01', '2026-01-01T00:00:00Z')",
                [],
            )
            .unwrap();
    }

    fn version_and_events(connection: &Connection) -> (u32, u32) {
        connection
            .query_row(
                "SELECT (SELECT user_version FROM pragma_user_version), (SELECT count(*) FROM event)",
                [],
                |row| Ok((row.get(0)?, row.get(1)?)),
            )
            .unwrap()
    }

    #[test]
    fn every_old_version_is_backed_up_and_keeps_its_progress() {
        for version in 1..MIGRATIONS.len() {
            let dir = tempfile::tempdir().unwrap();
            let path = dir.path().join("dojo.db");
            database_at(&path, version);

            let mut connection = Connection::open(&path).unwrap();
            apply(&mut connection, Some(&path)).unwrap();

            assert_eq!(
                version_and_events(&connection),
                (MIGRATIONS.len() as u32, 1),
                "from version {version}"
            );
            let backup = Connection::open(backup_path(&path, version as u32)).unwrap();
            assert_eq!(version_and_events(&backup), (version as u32, 1));
        }
    }

    #[test]
    fn a_new_or_current_database_is_not_backed_up() {
        let dir = tempfile::tempdir().unwrap();
        let path = dir.path().join("dojo.db");
        for _ in 0..2 {
            let mut connection = Connection::open(&path).unwrap();
            apply(&mut connection, Some(&path)).unwrap();
        }
        assert_eq!(std::fs::read_dir(dir.path()).unwrap().count(), 1);
    }

    #[test]
    fn a_database_from_a_newer_dojo_is_left_alone() {
        let mut connection = Connection::open_in_memory().unwrap();
        connection.pragma_update(None, "user_version", 99).unwrap();

        let error = apply(&mut connection, None).unwrap_err();

        assert!(error.to_string().contains("newer dojo"), "{error}");
    }
}

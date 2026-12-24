//! The learner's solutions folder: one directory per kata, committed to git when it passes.

use anyhow::{Context, Result};
use dojo_core::{CheckReport, Kata, Node, Phase, Sidequest, Track};
use dojo_runner::{copy_dir, copy_missing};
use std::path::{Path, PathBuf};
use std::process::Command;

/// The kata statement, copied into the kata folder so it opens next to the code.
pub const STATEMENT_FILE: &str = "README.md";
/// The folder of a track (next to its phases) that holds its practice katas.
pub const PRACTICE_FOLDER: &str = "practice";
/// The folder of a track (next to its phases) that holds its sidequest projects.
pub const SIDEQUESTS_FOLDER: &str = "sidequests";

#[derive(Debug, PartialEq, Eq)]
pub enum Prepared {
    Created,
    AlreadyThere,
}

#[derive(Debug, PartialEq, Eq)]
pub enum CommitOutcome {
    Committed,
    NothingToCommit,
    /// The commit could not be made; the text is git's own reason (not a repository, no
    /// `user.name`, a failing hook) or that git is not installed.
    GitUnavailable(String),
}

impl CommitOutcome {
    /// What the status line says after a pass; `committed` is the text for a commit.
    pub fn note(&self, committed: &str) -> String {
        match self {
            Self::Committed => format!(" {committed}"),
            Self::NothingToCommit => String::new(),
            Self::GitUnavailable(reason) => {
                let reason = reason
                    .lines()
                    .map(str::trim)
                    .find(|line| !line.is_empty())
                    .unwrap_or("git gave no reason");
                format!(" (Not committed: {reason})")
            }
        }
    }
}

#[derive(Debug, Clone)]
pub struct Workspace {
    root: PathBuf,
}

impl Workspace {
    pub fn new(root: &Path) -> Self {
        Self {
            root: root.to_path_buf(),
        }
    }

    pub fn root(&self) -> &Path {
        &self.root
    }

    /// Makes the workspace a git repository when it is not inside one yet, so the first
    /// passing kata can be committed. `Err` carries git's reason (or that it is missing).
    pub fn ensure_repository(&self) -> Result<(), String> {
        if self.git(&["rev-parse", "--is-inside-work-tree"]).is_ok() {
            return Ok(());
        }
        self.git(&["init", "--quiet", "--initial-branch", "main"])
    }

    /// `<root>/<track>/<phase>/<slug>`, e.g. `rust/p1/control-flow-workout`.
    pub fn kata_dir(&self, track: &Track, phase: &Phase, node: &Node) -> PathBuf {
        self.root.join(relative_kata_path(track, phase, node))
    }

    /// The folder of one language variant of a kata: the primary variant (and a kata in
    /// one language) keeps `kata_dir`; another one adds `.<language>`, e.g.
    /// `design-patterns/p0/daily-report.python`, so every language keeps its own work.
    pub fn variant_dir(&self, track: &Track, phase: &Phase, node: &Node, kata: &Kata) -> PathBuf {
        let dir = self.kata_dir(track, phase, node);
        match &kata.variant {
            Some(language) if !node.is_primary_kata(kata) => {
                let slug = node.id.rsplit('.').next().unwrap_or(&node.id);
                dir.with_file_name(format!("{slug}.{language}"))
            }
            _ => dir,
        }
    }

    /// `<root>/<track>/practice/<phase>-<node slug>-<practice slug>`: practice katas live
    /// apart from the track's own katas, so their checks never touch the node's folder.
    pub fn practice_dir(&self, track: &Track, phase: &Phase, node: &Node, slug: &str) -> PathBuf {
        let node_slug = node.id.rsplit('.').next().unwrap_or(&node.id);
        self.root
            .join(&track.id)
            .join(PRACTICE_FOLDER)
            .join(format!("{}-{node_slug}-{slug}", phase.id))
    }

    /// `<root>/<track>/sidequests/<slug>`: one project folder for every stage.
    pub fn sidequest_dir(&self, quest: &Sidequest) -> PathBuf {
        self.root
            .join(&quest.track_id)
            .join(SIDEQUESTS_FOLDER)
            .join(&quest.slug)
    }

    /// Brings a sidequest folder up to date after `passed` stages: creates it the first
    /// time, adds the starter files of every open stage without touching the learner's
    /// files, and rewrites `README.md` with the brief and the open stages.
    pub fn prepare_sidequest(&self, quest: &Sidequest, passed: usize) -> Result<Prepared> {
        let dir = self.sidequest_dir(quest);
        let prepared = if dir.exists() {
            Prepared::AlreadyThere
        } else {
            Prepared::Created
        };
        for stage in quest.stages.iter().take(passed + 1) {
            copy_missing(&stage.kata.starter_dir, &dir)
                .with_context(|| format!("cannot add the starter of stage `{}`", stage.slug))?;
        }
        std::fs::create_dir_all(&dir)
            .with_context(|| format!("cannot create {}", dir.display()))?;
        let statement = dir.join(STATEMENT_FILE);
        std::fs::write(&statement, sidequest_readme(quest, passed))
            .with_context(|| format!("cannot write {}", statement.display()))?;
        Ok(prepared)
    }

    /// Copies the starter the first time; never overwrites an existing solution. The copy
    /// is made next to `kata_dir` and renamed at the end, so an interrupted one is never
    /// taken for a kata folder.
    pub fn prepare(&self, kata: &Kata, kata_dir: &Path) -> Result<Prepared> {
        if kata_dir.exists() {
            let statement = kata_dir.join(STATEMENT_FILE);
            if !statement.exists() {
                std::fs::write(&statement, &kata.statement)
                    .with_context(|| format!("cannot write {}", statement.display()))?;
            }
            return Ok(Prepared::AlreadyThere);
        }
        let name = kata_dir.file_name().unwrap_or_default().to_string_lossy();
        let partial = kata_dir.with_file_name(format!(".{name}.partial"));
        if partial.exists() {
            std::fs::remove_dir_all(&partial)
                .with_context(|| format!("cannot remove {}", partial.display()))?;
        }
        copy_dir(&kata.starter_dir, &partial)
            .with_context(|| format!("cannot create {}", partial.display()))?;
        std::fs::write(partial.join(STATEMENT_FILE), &kata.statement)
            .with_context(|| format!("cannot write the statement in {}", partial.display()))?;
        rename_folder(&partial, kata_dir)
            .with_context(|| format!("cannot create {}", kata_dir.display()))?;
        Ok(Prepared::Created)
    }

    /// Commits only `kata_dir` with a message such as `rust/p1/loops: passed (6/6 tests)`.
    pub fn commit_pass(&self, kata_dir: &Path, report: &CheckReport) -> CommitOutcome {
        let Ok(relative) = kata_dir.strip_prefix(&self.root) else {
            return CommitOutcome::GitUnavailable("the kata is outside the workspace".to_string());
        };
        let pathspec = relative.to_string_lossy().replace('\\', "/");
        if let Err(reason) = self.git(&["rev-parse", "--is-inside-work-tree"]) {
            return CommitOutcome::GitUnavailable(reason);
        }
        if let Err(reason) = self.git(&["add", "--", &pathspec]) {
            return CommitOutcome::GitUnavailable(reason);
        }
        if self
            .git(&["diff", "--cached", "--quiet", "--", &pathspec])
            .is_ok()
        {
            return CommitOutcome::NothingToCommit;
        }
        let message = format!("{pathspec}: passed ({})", report.summary());
        match self.git(&["commit", "--quiet", "--message", &message, "--", &pathspec]) {
            Ok(()) => CommitOutcome::Committed,
            Err(reason) => CommitOutcome::GitUnavailable(reason),
        }
    }

    fn git(&self, args: &[&str]) -> Result<(), String> {
        let output = Command::new("git")
            .arg("-C")
            .arg(&self.root)
            .args(args)
            .output()
            .map_err(|_| "git is not installed or not on the PATH".to_string())?;
        if output.status.success() {
            Ok(())
        } else {
            Err(String::from_utf8_lossy(&output.stderr).trim().to_string())
        }
    }
}

/// The brief and every stage opened after `passed` stages; later ones stay hidden.
pub fn sidequest_readme(quest: &Sidequest, passed: usize) -> String {
    let total = quest.stages.len();
    let mut text = format!(
        "<!-- Written by the dojo: it is rewritten when a stage opens. -->\n\n{}\n",
        quest.statement.trim_end()
    );
    for (index, stage) in quest.stages.iter().enumerate().take(passed + 1) {
        let mark = if index < passed { "✓ " } else { "" };
        text.push_str(&format!(
            "\n---\n\n## {mark}Stage {} of {total}: {}\n\n{}\n",
            index + 1,
            stage.title,
            stage.kata.statement.trim_end()
        ));
    }
    if passed < total {
        text.push_str(&format!(
            "\n---\n\nSave any file to check stage {}. The contract tests of the earlier stages keep running; {} more stage(s) open after this one.\n",
            passed + 1,
            total - passed - 1
        ));
    }
    text
}

/// Renames a folder that was just written. On Windows an antivirus or an indexer may still
/// hold one of its files for a moment, so a refusal is tried again for up to a second.
fn rename_folder(from: &Path, to: &Path) -> std::io::Result<()> {
    for _ in 0..10 {
        if std::fs::rename(from, to).is_ok() {
            return Ok(());
        }
        std::thread::sleep(std::time::Duration::from_millis(100));
    }
    std::fs::rename(from, to)
}

fn relative_kata_path(track: &Track, phase: &Phase, node: &Node) -> PathBuf {
    let slug = node.id.rsplit('.').next().unwrap_or(&node.id);
    PathBuf::from(&track.id).join(&phase.id).join(slug)
}

#[cfg(test)]
mod tests {
    use super::*;
    use dojo_core::{CheckOutcome, RunnerSpec, TestCase};
    use std::fs;

    fn kata_with_starter(root: &Path) -> Kata {
        let starter = root.join("starter");
        fs::create_dir_all(starter.join("src")).unwrap();
        fs::write(starter.join("src/lib.rs"), "todo").unwrap();
        Kata {
            variant: None,
            naive_dir: None,
            statement: String::new(),
            starter_dir: starter,
            tests_dir: root.join("tests"),
            reference_dir: root.join("reference"),
            runner: RunnerSpec {
                image: "dojo-rust".into(),
                timeout_secs: 60,
            },
            hints: vec![],
        }
    }

    fn passing_report() -> CheckReport {
        CheckReport {
            outcome: CheckOutcome::Passed,
            tests: vec![TestCase {
                name: "a".into(),
                passed: true,
                message: None,
            }],
            details: String::new(),
            duration_ms: 1,
        }
    }

    fn git(dir: &Path, args: &[&str]) -> String {
        let output = Command::new("git")
            .arg("-C")
            .arg(dir)
            .args(args)
            .output()
            .unwrap();
        assert!(
            output.status.success(),
            "{}",
            String::from_utf8_lossy(&output.stderr)
        );
        String::from_utf8_lossy(&output.stdout).trim().to_string()
    }

    #[test]
    fn prepare_copies_the_starter_once_and_keeps_learner_changes() {
        let dir = tempfile::tempdir().unwrap();
        let kata = kata_with_starter(dir.path());
        let workspace = Workspace::new(&dir.path().join("ws"));
        let kata_dir = workspace.root().join("rust/p0/hello");

        assert_eq!(
            workspace.prepare(&kata, &kata_dir).unwrap(),
            Prepared::Created
        );
        fs::write(kata_dir.join("src/lib.rs"), "my solution").unwrap();
        assert_eq!(
            workspace.prepare(&kata, &kata_dir).unwrap(),
            Prepared::AlreadyThere
        );

        assert_eq!(
            fs::read_to_string(kata_dir.join("src/lib.rs")).unwrap(),
            "my solution"
        );
    }

    #[test]
    fn a_copy_interrupted_halfway_is_started_again() {
        let dir = tempfile::tempdir().unwrap();
        let kata = kata_with_starter(dir.path());
        let workspace = Workspace::new(&dir.path().join("ws"));
        let kata_dir = workspace.root().join("rust/p0/hello");
        let partial = workspace.root().join("rust/p0/.hello.partial");
        fs::create_dir_all(&partial).unwrap();
        fs::write(partial.join("half.rs"), "half a file").unwrap();

        assert_eq!(
            workspace.prepare(&kata, &kata_dir).unwrap(),
            Prepared::Created
        );

        assert!(kata_dir.join("src/lib.rs").is_file());
        assert!(!kata_dir.join("half.rs").exists());
        assert!(!partial.exists());
    }

    #[test]
    fn commit_pass_commits_only_the_kata_folder_and_only_when_it_changed() {
        let dir = tempfile::tempdir().unwrap();
        let root = dir.path().join("ws");
        fs::create_dir_all(&root).unwrap();
        git(&root, &["init", "--quiet", "-b", "main"]);
        git(&root, &["config", "user.name", "Test"]);
        git(&root, &["config", "user.email", "test@example.com"]);
        fs::write(root.join("notes.txt"), "not mine to commit").unwrap();
        let workspace = Workspace::new(&root);
        let kata_dir = root.join("rust/p0/hello");
        workspace
            .prepare(&kata_with_starter(dir.path()), &kata_dir)
            .unwrap();

        assert_eq!(
            workspace.commit_pass(&kata_dir, &passing_report()),
            CommitOutcome::Committed
        );
        assert_eq!(
            git(&root, &["log", "-1", "--format=%s"]),
            "rust/p0/hello: passed (1/1 tests passed)"
        );
        assert_eq!(git(&root, &["status", "--porcelain"]), "?? notes.txt");
        assert_eq!(
            workspace.commit_pass(&kata_dir, &passing_report()),
            CommitOutcome::NothingToCommit
        );
    }

    #[test]
    fn a_new_workspace_becomes_a_repository_and_one_inside_a_repository_is_left_alone() {
        let dir = tempfile::tempdir().unwrap();
        let workspace = Workspace::new(dir.path());

        workspace.ensure_repository().unwrap();
        assert!(dir.path().join(".git").is_dir());

        let nested = dir.path().join("nested");
        fs::create_dir_all(&nested).unwrap();
        Workspace::new(&nested).ensure_repository().unwrap();
        assert!(!nested.join(".git").exists());
    }

    #[test]
    fn the_status_note_gives_the_reason_git_gave() {
        let failed = CommitOutcome::GitUnavailable("\nfatal: empty ident name\nhint".into());
        assert_eq!(
            failed.note("x"),
            " (Not committed: fatal: empty ident name)"
        );
        assert_eq!(CommitOutcome::Committed.note("Committed."), " Committed.");
        assert_eq!(CommitOutcome::NothingToCommit.note("x"), "");
    }

    #[test]
    fn commit_pass_outside_a_repository_reports_git_unavailable() {
        let dir = tempfile::tempdir().unwrap();
        let workspace = Workspace::new(dir.path());
        let kata_dir = dir.path().join("rust/p0/hello");
        fs::create_dir_all(&kata_dir).unwrap();

        assert!(matches!(
            workspace.commit_pass(&kata_dir, &passing_report()),
            CommitOutcome::GitUnavailable(_)
        ));
    }
}

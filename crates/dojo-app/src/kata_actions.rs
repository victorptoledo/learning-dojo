//! What the learner can do with a kata: start it, check it, open it, and what
//! happens when a check finishes (history, completion, auto-commit).

use crate::app::{App, NodeKey, checkpoint_missing_part, refusal_message};
use crate::checks::{CheckTarget, FinishedCheck, TargetKind};
use crate::workspace::{PRACTICE_FOLDER, Prepared, SIDEQUESTS_FOLDER, STATEMENT_FILE};
use chrono::Utc;
use dojo_core::{CheckRecord, CheckReport, Evidence, Kata, Node, Refusal, Track};
use std::path::{Component, Path, PathBuf};
use std::time::{Duration, Instant};

/// Ignore file events in a kata folder for this long after creating it.
const QUIET_AFTER_CREATE: Duration = Duration::from_secs(3);

/// The selected node when it is a kata, with everything needed to act on it.
pub struct SelectedKata<'a> {
    pub track: &'a Track,
    pub node: &'a Node,
    pub kata: &'a Kata,
    pub dir: PathBuf,
}

impl App {
    pub fn selected_kata(&self) -> Option<SelectedKata<'_>> {
        let track = self.active_track();
        let (phase, node) = self.tree.selected(track)?;
        let kata = self.chosen_kata(&track.id, node)?;
        let dir = self.workspace.variant_dir(track, phase, node, kata);
        Some(SelectedKata {
            track,
            node,
            kata,
            dir,
        })
    }

    /// The languages a kata of `track_id` is looked for in, best first: the one picked
    /// for the track with `L`, then the bridge language (D079).
    fn kata_preferences(&self, track_id: &str) -> Vec<&str> {
        let settings = &self.profile.settings;
        settings
            .kata_languages
            .get(track_id)
            .map(String::as_str)
            .into_iter()
            .chain([settings.bridge_from.as_str()])
            .collect()
    }

    /// The variant of `node`'s kata the learner works on (the only one for a kata in one
    /// language).
    pub fn chosen_kata<'a>(&self, track_id: &str, node: &'a Node) -> Option<&'a Kata> {
        node.kata_for(&self.kata_preferences(track_id))
    }

    /// The folder of the chosen variant, or the node's folder for a lesson.
    pub fn chosen_dir(&self, track: &Track, phase: &dojo_core::Phase, node: &Node) -> PathBuf {
        match self.chosen_kata(&track.id, node) {
            Some(kata) => self.workspace.variant_dir(track, phase, node, kata),
            None => self.workspace.kata_dir(track, phase, node),
        }
    }

    /// L: the next language of the selected kata, for every kata of the track.
    pub fn switch_kata_language(&mut self) {
        let track = self.active_track();
        let Some((_, node)) = self.tree.selected(track) else {
            return;
        };
        let languages: Vec<String> = node
            .kata_languages()
            .into_iter()
            .map(String::from)
            .collect();
        let current = self
            .chosen_kata(&track.id, node)
            .and_then(|kata| kata.variant.clone());
        let track_id = track.id.clone();
        if languages.is_empty() {
            self.status_message = Some(match node.kata.as_ref() {
                Some(kata) => format!(
                    "This kata comes only in {}.",
                    crate::ui::language_label(kata.language())
                ),
                None => "Only katas have a language to choose.".to_string(),
            });
            return;
        }
        let next = current
            .and_then(|language| languages.iter().position(|known| *known == language))
            .map_or(0, |index| (index + 1) % languages.len());
        let chosen = languages[next].clone();
        // Another language may need another runner image: check the setup again.
        self.setup_cleared.retain(|(track, _)| *track != track_id);
        self.profile
            .settings
            .kata_languages
            .insert(track_id, chosen.clone());
        self.save_settings();
        let names = languages
            .iter()
            .map(|language| crate::bridge_picker::language_name(language))
            .collect::<Vec<_>>()
            .join(", ");
        self.status_message = Some(format!(
            "Katas of this track in {} from now on ([L] again for {names}).",
            crate::bridge_picker::language_name(&chosen)
        ));
    }

    /// Enter: opens the selected kata (creating its folder first) or lesson in the editor.
    pub fn activate_selected(&mut self) {
        if self.begin_setup_if_needed() {
            return;
        }
        match self.selected_kata() {
            Some(selected) => {
                let (kata, dir) = (selected.kata.clone(), selected.dir.clone());
                self.start_kata(&kata, &dir);
            }
            None => self.open_lesson_document(),
        }
    }

    fn start_kata(&mut self, kata: &Kata, dir: &Path) {
        let prepared = match self.workspace.prepare(kata, dir) {
            Ok(prepared) => prepared,
            Err(error) => {
                self.status_message =
                    Some(format!("⚠ Could not create the kata folder: {error:#}"));
                return;
            }
        };
        if prepared == Prepared::Created {
            self.quiet_new_folder(dir);
            if let Some(code_workspace) = &self.code_workspace
                && let Err(error) = code_workspace.write()
            {
                self.status_message = Some(format!(
                    "⚠ Could not update the VS Code workspace: {error:#}"
                ));
            }
        }
        let opened = self.open_kata_folder(dir);
        let created = if prepared == Prepared::Created {
            "Kata folder created. "
        } else {
            ""
        };
        self.status_message = Some(format!(
            "{created}{opened} Save a file to run the checks, or press [C]."
        ));
    }

    /// Opens the kata folder with its statement and code, and says what happened.
    pub(crate) fn open_kata_folder(&self, dir: &Path) -> String {
        let mut files = vec![
            dir.join(STATEMENT_FILE),
            dir.join("src").join("lib.rs"),
            dir.join("src").join("main.rs"),
        ];
        files.extend(java_sources(&dir.join("src").join("main").join("java")));
        files.extend(shell_scripts(dir));
        files.extend(["Dockerfile", "compose.yaml"].map(|name| dir.join(name)));
        files.extend(sql_files(dir));
        files.extend(python_modules(dir));
        files.extend(yaml_manifests(dir));
        files.extend(devops_files(dir));
        files.extend(go_sources(dir));
        files.extend(typescript_modules(dir));
        files.extend(cpp_sources(dir));
        files.extend(aws_documents(dir));
        files.extend(web_files(dir));
        files.extend(csharp_sources(dir));
        let existing: Vec<_> = files.into_iter().filter(|file| file.is_file()).collect();
        match self.editor.open_folder(dir, &existing) {
            Ok(()) => format!("Opened {} in `{}`.", dir.display(), self.editor.command()),
            Err(error) => format!(
                "⚠ {error}. Set `editor` in ~/.dojo/config.toml. The kata is in {}.",
                dir.display()
            ),
        }
    }

    /// C: checks the selected kata now.
    pub fn check_selected(&mut self) {
        let Some(selected) = self.selected_kata() else {
            self.status_message = Some("Only katas have checks.".to_string());
            return;
        };
        if !selected.dir.exists() {
            self.status_message = Some("Press Enter to start this kata first.".to_string());
            return;
        }
        let target = CheckTarget {
            track_id: selected.track.id.clone(),
            node_id: selected.node.id.clone(),
            kata_dir: selected.dir.clone(),
            kind: TargetKind::Node,
        };
        let kata = selected.kata.clone();
        self.start_check(target, kata);
    }

    pub(crate) fn start_check(&mut self, target: CheckTarget, kata: Kata) {
        let label = target.node_id.clone();
        self.status_message = Some(if self.checks.start(target, kata) {
            format!("⏳ Checking {label} in Docker…")
        } else {
            format!("⏳ A check is running; {label} is checked again as soon as it finishes.")
        });
    }

    /// O: opens the selected kata folder in the configured editor.
    pub fn open_selected(&mut self) {
        let Some(selected) = self.selected_kata() else {
            self.status_message = Some("Only katas have a folder to open.".to_string());
            return;
        };
        if !selected.dir.exists() {
            self.status_message = Some("Press Enter to start this kata first.".to_string());
            return;
        }
        let dir = selected.dir.clone();
        self.status_message = Some(self.open_kata_folder(&dir));
    }

    /// A file changed in the workspace: check the kata it belongs to.
    pub fn on_workspace_change(&mut self, changed: &Path) {
        if self.is_quiet(changed) {
            return;
        }
        let Some((track_id, phase_id, slug)) = kata_components(self.workspace.root(), changed)
        else {
            return;
        };
        if phase_id == PRACTICE_FOLDER {
            if let Some((target, kata)) = self.practice_target(&track_id, &slug) {
                self.start_check(target, kata);
            }
            return;
        }
        if phase_id == SIDEQUESTS_FOLDER {
            self.check_sidequest_folder(&track_id, &slug);
            return;
        }
        // `daily-report.python` is the Python variant of the `daily-report` kata.
        let (node_slug, language) = match slug.split_once('.') {
            Some((node_slug, language)) => (node_slug, Some(language)),
            None => (slug.as_str(), None),
        };
        let node_id = format!("{track_id}.{phase_id}.{node_slug}");
        let Some(track) = self.catalog.track(&track_id) else {
            return;
        };
        let Some(node) = track.node(&node_id) else {
            return;
        };
        let kata = match language {
            Some(language) => node.kata_variant(language),
            None => node.kata.as_ref(),
        };
        let Some(kata) = kata.cloned() else {
            return;
        };
        let kata_dir = self
            .workspace
            .root()
            .join(&track_id)
            .join(&phase_id)
            .join(&slug);
        self.start_check(
            CheckTarget {
                track_id,
                node_id,
                kata_dir,
                kind: TargetKind::Node,
            },
            kata,
        );
    }

    /// Ignores file events in a freshly created kata or practice folder for a moment.
    pub(crate) fn quiet_new_folder(&mut self, dir: &Path) {
        self.quiet_kata = Some((dir.to_path_buf(), Instant::now() + QUIET_AFTER_CREATE));
    }

    /// True while the dojo's own copy of a fresh starter is still settling.
    fn is_quiet(&self, changed: &Path) -> bool {
        self.quiet_kata
            .as_ref()
            .is_some_and(|(dir, until)| changed.starts_with(dir) && Instant::now() < *until)
    }

    /// Called every tick: applies the result of a finished background check.
    pub fn poll_checks(&mut self) {
        if let Some(finished) = self.checks.poll() {
            self.finish_check(finished);
            // A save made while that check ran: check the newer files now.
            if let Some(target) = self.checks.start_pending()
                && let Some(message) = &mut self.status_message
            {
                message.push_str(&format!(" ⏳ Checking {} again…", target.node_id));
            }
        }
    }

    /// True while something runs behind the screen and changes it without a key press: a
    /// check, a setup job or the clock of a mock exam.
    pub fn has_background_work(&self) -> bool {
        self.checks.running().is_some()
            || self
                .setup
                .as_ref()
                .is_some_and(|setup| setup.busy.is_some())
            || self
                .exam
                .as_ref()
                .is_some_and(|exam| exam.stage == crate::exam_sim::ExamStage::Running)
    }

    pub fn is_checking(&self, track_id: &str, node_id: &str) -> bool {
        self.checks
            .running()
            .is_some_and(|target| target.track_id == track_id && target.node_id == node_id)
    }

    pub(crate) fn finish_check(&mut self, finished: FinishedCheck) {
        let FinishedCheck { target, result } = finished;
        let report = match result {
            Ok(report) => report,
            Err(reason) => {
                self.status_message = Some(format!("⚠ {reason}"));
                return;
            }
        };
        let key: NodeKey = (target.track_id.clone(), target.node_id.clone());
        let record =
            CheckRecord::from_report(&target.track_id, &target.node_id, &report, Utc::now());
        if let Err(error) = self.store.append_check(&record) {
            self.status_message = Some(format!("⚠ Could not save the check: {error}"));
            return;
        }
        let attempts = self
            .check_history
            .get(&key)
            .map_or(0, |(_, attempts)| *attempts)
            + 1;
        self.check_history.insert(key.clone(), (record, attempts));
        self.status_message = Some(if report.is_pass() && target.kind == TargetKind::Practice {
            self.reward_practice(&target, &report)
        } else if report.is_pass() && target.kind == TargetKind::Stage {
            self.reward_stage(&target, &report)
        } else if report.is_pass() {
            self.reward_pass(&target, &report)
        } else {
            format!(
                "❌ {} — {}. Details in the kata panel.",
                target.node_id,
                report.summary()
            )
        });
        self.last_reports.insert(key, report);
    }

    /// Completes the kata (first pass only) and commits the solution.
    fn reward_pass(&mut self, target: &CheckTarget, report: &CheckReport) -> String {
        let decision = self
            .catalog
            .track(&target.track_id)
            .and_then(|track| Some((track, track.node(&target.node_id)?)))
            .map(|(track, node)| {
                let key = (track.id.clone(), node.id.clone());
                let evidence = self.evidence_for(&key, node, Evidence::Checks(report));
                (
                    evidence,
                    self.profile
                        .complete_by_evidence(track, node, evidence, Self::today()),
                )
            });
        let missing_part = decision
            .as_ref()
            .and_then(|(evidence, _)| checkpoint_missing_part(evidence));
        let decision = decision.map(|(_, decision)| decision);
        let progress = match decision {
            Some(Ok(event)) => self.record_completion(event),
            Some(Err(Refusal::AlreadyCompleted)) | None => String::new(),
            Some(Err(Refusal::NotPassed)) if missing_part.is_some() => {
                format!(" {}", missing_part.unwrap_or_default())
            }
            Some(Err(refusal)) => format!(" {}", refusal_message(refusal)),
        };
        let commit = self
            .workspace
            .commit_pass(&target.kata_dir, report)
            .note("Solution committed.");
        format!(
            "✅ {} — {}.{progress}{commit}",
            target.node_id,
            report.summary()
        )
    }
}

/// The learner's Java classes, the files a Java kata asks to edit (at most three).
/// The scripts of a Linux kata: the `.sh` files at the top of its folder.
fn shell_scripts(dir: &Path) -> Vec<PathBuf> {
    let Ok(entries) = std::fs::read_dir(dir) else {
        return Vec::new();
    };
    let mut scripts: Vec<PathBuf> = entries
        .flatten()
        .map(|entry| entry.path())
        .filter(|path| path.is_file() && path.extension().is_some_and(|ext| ext == "sh"))
        .collect();
    scripts.sort();
    scripts
}

/// The queries of a SQL kata: the `.sql` files at the top of its folder (not `fixture/`).
fn sql_files(dir: &Path) -> Vec<PathBuf> {
    let Ok(entries) = std::fs::read_dir(dir) else {
        return Vec::new();
    };
    let mut files: Vec<PathBuf> = entries
        .flatten()
        .map(|entry| entry.path())
        .filter(|path| path.is_file() && path.extension().is_some_and(|ext| ext == "sql"))
        .collect();
    files.sort();
    files
}

/// The modules of a Python kata: the `.py` files at the top of its folder.
fn python_modules(dir: &Path) -> Vec<PathBuf> {
    let Ok(entries) = std::fs::read_dir(dir) else {
        return Vec::new();
    };
    let mut modules: Vec<PathBuf> = entries
        .flatten()
        .map(|entry| entry.path())
        .filter(|path| path.is_file() && path.extension().is_some_and(|ext| ext == "py"))
        .collect();
    modules.sort();
    modules
}

/// The manifests of a Kubernetes kata: the `.yaml` files at the top of its folder
/// (`compose.yaml` is already opened for Docker katas).
fn yaml_manifests(dir: &Path) -> Vec<PathBuf> {
    let Ok(entries) = std::fs::read_dir(dir) else {
        return Vec::new();
    };
    let mut manifests: Vec<PathBuf> = entries
        .flatten()
        .map(|entry| entry.path())
        .filter(|path| path.is_file() && path.extension().is_some_and(|ext| ext == "yaml"))
        .filter(|path| path.file_name().is_some_and(|name| name != "compose.yaml"))
        .collect();
    manifests.sort();
    manifests
}

/// The files of a DevOps kata that `yaml_manifests` does not open: its workflows and the
/// `.tf` files at the top of its folder.
fn devops_files(dir: &Path) -> Vec<PathBuf> {
    let mut files = Vec::new();
    for (folder, extensions) in [
        (dir.join(".github").join("workflows"), &["yml", "yaml"][..]),
        (dir.to_path_buf(), &["tf"][..]),
    ] {
        let Ok(entries) = std::fs::read_dir(&folder) else {
            continue;
        };
        let mut found: Vec<PathBuf> = entries
            .flatten()
            .map(|entry| entry.path())
            .filter(|path| {
                path.is_file()
                    && path
                        .extension()
                        .is_some_and(|ext| extensions.iter().any(|wanted| ext == *wanted))
            })
            .collect();
        found.sort();
        files.extend(found);
    }
    files
}

/// The code of a Go kata: the `.go` files at the top of its folder, tests left out.
fn go_sources(dir: &Path) -> Vec<PathBuf> {
    let Ok(entries) = std::fs::read_dir(dir) else {
        return Vec::new();
    };
    let mut sources: Vec<PathBuf> = entries
        .flatten()
        .map(|entry| entry.path())
        .filter(|path| path.is_file() && path.extension().is_some_and(|ext| ext == "go"))
        .filter(|path| !path.to_string_lossy().ends_with("_test.go"))
        .collect();
    sources.sort();
    sources
}

/// The modules of a TypeScript or React kata: the `.ts` and `.tsx` files at the top of its folder.
fn typescript_modules(dir: &Path) -> Vec<PathBuf> {
    let Ok(entries) = std::fs::read_dir(dir) else {
        return Vec::new();
    };
    let mut modules: Vec<PathBuf> = entries
        .flatten()
        .map(|entry| entry.path())
        .filter(|path| {
            path.is_file()
                && path
                    .extension()
                    .is_some_and(|ext| ext == "ts" || ext == "tsx")
        })
        .collect();
    modules.sort();
    modules
}

/// The code of a C++ kata: the headers and sources at the top of its folder, tests left out.
fn cpp_sources(dir: &Path) -> Vec<PathBuf> {
    let Ok(entries) = std::fs::read_dir(dir) else {
        return Vec::new();
    };
    let mut sources: Vec<PathBuf> = entries
        .flatten()
        .map(|entry| entry.path())
        .filter(|path| path.is_file() && crate::review_prompt::is_cpp_source(path))
        .collect();
    // Headers first: they hold the declarations the statement talks about.
    sources.sort_by_key(|path| {
        (
            path.extension().is_some_and(|ext| ext == "cpp"),
            path.clone(),
        )
    });
    sources
}

/// The policies and Guard rules of an AWS kata: the `.json` and `.guard` files at the top
/// of its folder (its templates and modules are opened as YAML and Python files).
fn aws_documents(dir: &Path) -> Vec<PathBuf> {
    let Ok(entries) = std::fs::read_dir(dir) else {
        return Vec::new();
    };
    let mut documents: Vec<PathBuf> = entries
        .flatten()
        .map(|entry| entry.path())
        .filter(|path| {
            path.is_file()
                && path
                    .extension()
                    .is_some_and(|ext| ext == "json" || ext == "guard")
        })
        .collect();
    documents.sort();
    documents
}

/// The page, styles and scripts of a Frontend kata: the `.html`, `.css` and `.js` files at the
/// top of its folder.
fn web_files(dir: &Path) -> Vec<PathBuf> {
    let Ok(entries) = std::fs::read_dir(dir) else {
        return Vec::new();
    };
    let mut files: Vec<PathBuf> = entries
        .flatten()
        .map(|entry| entry.path())
        .filter(|path| path.is_file())
        .filter(|path| {
            path.extension()
                .is_some_and(|ext| ext == "html" || ext == "css" || ext == "js")
        })
        .collect();
    files.sort();
    files
}

fn java_sources(dir: &Path) -> Vec<PathBuf> {
    let mut found = Vec::new();
    let mut pending = vec![dir.to_path_buf()];
    while let Some(next) = pending.pop() {
        let Ok(entries) = std::fs::read_dir(&next) else {
            continue;
        };
        for path in entries.flatten().map(|entry| entry.path()) {
            if path.is_dir() {
                pending.push(path);
            } else if path.extension().is_some_and(|ext| ext == "java") {
                found.push(path);
            }
        }
    }
    found.sort();
    found.truncate(3);
    found
}

/// `<root>/<track>/<phase>/<slug>/...` → `(track, phase, slug)`.
fn kata_components(root: &Path, changed: &Path) -> Option<(String, String, String)> {
    let relative = changed.strip_prefix(root).ok()?;
    let mut parts = relative
        .components()
        .filter_map(|component| match component {
            Component::Normal(name) => Some(name.to_string_lossy().into_owned()),
            _ => None,
        });
    Some((parts.next()?, parts.next()?, parts.next()?))
}

/// The code of a C# kata: the `.cs` files at the top of its folder (tests live in `tests/`).
fn csharp_sources(dir: &Path) -> Vec<PathBuf> {
    let Ok(entries) = std::fs::read_dir(dir) else {
        return Vec::new();
    };
    let mut sources: Vec<PathBuf> = entries
        .flatten()
        .map(|entry| entry.path())
        .filter(|path| path.is_file() && path.extension().is_some_and(|ext| ext == "cs"))
        .collect();
    sources.sort();
    sources.truncate(3);
    sources
}

#[cfg(test)]
mod tests {
    use super::kata_components;
    use std::path::Path;

    #[test]
    fn maps_a_changed_file_to_its_kata() {
        let root = Path::new("/ws");
        assert_eq!(
            kata_components(
                root,
                Path::new("/ws/rust/p1/control-flow-workout/src/lib.rs")
            ),
            Some(("rust".into(), "p1".into(), "control-flow-workout".into()))
        );
        assert_eq!(kata_components(root, Path::new("/ws/README.md")), None);
        assert_eq!(
            kata_components(root, Path::new("/elsewhere/rust/p1/x/a.rs")),
            None
        );
    }
}

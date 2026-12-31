//! End-to-end tests of the app with the real content, an in-memory store and a fake runner.

use crate::app::{App, Screen, Services};
use crate::editor::Editor;
use crate::environment::Environment;
use crate::ui::render;
use crate::workspace::Workspace;
use dojo_core::{
    CheckOutcome, CheckReport, Kata, KataRunner, Mode, ProgressStore, QuestionKind, RunnerError,
    TestCase,
};
use dojo_store::{SqliteStore, import_v1_profile};
use ratatui::{Terminal, backend::TestBackend};
use std::path::Path;
use std::process::Command;
use std::sync::{Arc, Mutex};
use tempfile::TempDir;

/// Runner double: returns queued outcomes instead of starting Docker.
struct FakeRunner {
    outcomes: Mutex<Vec<CheckOutcome>>,
    /// The runner image of every kata checked, in order.
    images: Mutex<Vec<String>>,
}

impl FakeRunner {
    fn returning(outcomes: &[CheckOutcome]) -> Arc<Self> {
        Arc::new(Self {
            outcomes: Mutex::new(outcomes.iter().rev().copied().collect()),
            images: Mutex::new(Vec::new()),
        })
    }
}

impl KataRunner for FakeRunner {
    fn check(&self, kata: &Kata, _solution_dir: &Path) -> Result<CheckReport, RunnerError> {
        self.images.lock().unwrap().push(kata.runner.image.clone());
        let outcome = self
            .outcomes
            .lock()
            .unwrap()
            .pop()
            .ok_or("no outcome queued")?;
        let passed = outcome == CheckOutcome::Passed;
        Ok(CheckReport {
            outcome,
            tests: vec![
                TestCase {
                    name: "a".into(),
                    passed: true,
                    message: None,
                },
                TestCase {
                    name: "b".into(),
                    passed,
                    message: (!passed).then(|| "left: 1 right: 2".to_string()),
                },
            ],
            details: if passed {
                String::new()
            } else {
                "---- b stdout ----\nleft: 1 right: 2".into()
            },
            duration_ms: 5,
        })
    }
}

struct Harness {
    app: App,
    workspace: TempDir,
}

fn harness(store: SqliteStore, mode: Mode, runner: Arc<FakeRunner>) -> Harness {
    harness_with(store, mode, runner, None)
}

fn harness_with(
    store: SqliteStore,
    mode: Mode,
    runner: Arc<FakeRunner>,
    environment: Option<Environment>,
) -> Harness {
    let workspace = TempDir::new().unwrap();
    let services = Services {
        store: Box::new(store),
        runner,
        workspace: Workspace::new(workspace.path()),
        editor: Editor::new("no-editor-in-tests"),
        code_workspace: None,
        environment,
        clipboard: None,
    };
    Harness {
        app: App::new(real_catalog(), services, mode).unwrap(),
        workspace,
    }
}

fn real_catalog() -> dojo_core::Catalog {
    let content = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../content");
    dojo_content::load(&content).unwrap().catalog
}

fn memory_store() -> SqliteStore {
    SqliteStore::open_in_memory().unwrap()
}

fn screen_text(app: &App) -> String {
    let mut terminal = Terminal::new(TestBackend::new(160, 40)).unwrap();
    terminal.draw(|frame| render(frame, app)).unwrap();
    terminal
        .backend()
        .buffer()
        .content()
        .iter()
        .map(|cell| cell.symbol())
        .collect()
}

fn selected_ids(app: &App) -> (String, String) {
    let track = app.active_track();
    let (_, node) = app.tree.selected(track).unwrap();
    (track.id.clone(), node.id.clone())
}

/// Opens the node's track (the id's first part) with the cursor on `node_id`.
fn select(app: &mut App, node_id: &str) {
    let track_id = node_id.split('.').next().unwrap();
    app.selector_cursor = app.catalog.track_index(track_id).unwrap();
    app.confirm_selection();
    let track = &app.catalog.tracks[app.active_track_index()];
    assert!(app.tree.select_node(track, node_id), "{node_id} not found");
}

fn run_check(app: &mut App) {
    app.check_selected();
    let finished = app.checks.wait().expect("a check was started");
    app.finish_check(finished);
}

/// Answers every question of the open quiz, `wrong` of them incorrectly, and closes it.
fn take_quiz(app: &mut App, wrong: usize) {
    for index in 0.. {
        let session = app.quiz.as_mut().expect("a quiz is open");
        if session.score().is_some() {
            break;
        }
        let answer_wrong = index < wrong;
        match session.question().kind.clone() {
            QuestionKind::SingleChoice { options, answer } => {
                let pick = if answer_wrong {
                    (answer + 1) % options.len()
                } else {
                    answer
                };
                session.choose(pick + 1);
            }
            QuestionKind::Text { answers } => {
                let typed = if answer_wrong {
                    "definitely wrong".to_string()
                } else {
                    answers[0].clone()
                };
                typed.chars().for_each(|c| session.type_char(c));
                session.confirm();
            }
        }
        session.confirm();
    }
    app.close_finished_quiz();
}

/// Completes `node_id` (a Rust lesson) by passing its quiz.
fn pass_lesson(app: &mut App, node_id: &str) {
    select(app, node_id);
    app.start_lesson_quiz();
    take_quiz(app, 0);
    assert!(
        app.profile
            .is_completed(node_id.split('.').next().unwrap(), node_id),
        "{node_id} completed"
    );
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

fn init_repo(dir: &Path) {
    git(dir, &["init", "--quiet", "-b", "main"]);
    git(dir, &["config", "user.name", "Test"]);
    git(dir, &["config", "user.email", "test@example.com"]);
}

#[test]
fn renders_real_content_after_importing_a_v1_profile() {
    let dir = TempDir::new().unwrap();
    let v1_path = dir.path().join("profile.json");
    std::fs::write(
        &v1_path,
        r#"{"name":"Dev Sensei","total_xp":100,"current_streak":1,"best_streak":1,
           "last_trained":"2026-11-14","active_track_id":"rust",
           "track_progress":{"rust":["rust-01-setup"]}}"#,
    )
    .unwrap();
    let mut store = memory_store();
    import_v1_profile(&v1_path, &real_catalog(), &mut store, App::today()).unwrap();

    let mut h = harness(store, Mode::Learner, FakeRunner::returning(&[]));

    assert!(h.app.profile.is_completed("rust", "rust.p0.setup"));
    let screen = screen_text(&h.app);
    assert!(screen.contains("Rust"), "{screen}");
    assert!(screen.contains("First Steps"), "{screen}");
    assert!(
        screen.contains("Cargo, rustc and the Toolchain"),
        "{screen}"
    );

    h.app.open_selector();
    let available = format!("{} available", h.app.catalog.tracks.len());
    assert!(screen_text(&h.app).contains(&available));
}

#[test]
fn learner_completes_a_lesson_by_its_quiz_and_cannot_undo_it() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p0.setup");

    h.app.toggle_selected();
    assert!(
        !h.app.profile.is_completed("rust", "rust.p0.setup"),
        "a lesson cannot be ticked"
    );
    assert!(h.app.status_message.as_deref().unwrap().contains("quiz"));

    pass_lesson(&mut h.app, "rust.p0.setup");
    assert!(h.app.status_message.as_deref().unwrap().contains("+100 XP"));

    h.app.toggle_selected();
    assert!(h.app.profile.is_completed("rust", "rust.p0.setup"));
    assert!(h.app.status_message.as_deref().unwrap().contains("--dev"));
}

#[test]
fn a_failed_quiz_is_recorded_but_does_not_complete_the_lesson() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p0.setup");
    h.app.start_lesson_quiz();
    assert!(screen_text(&h.app).contains("Question 1 of 5"));

    take_quiz(&mut h.app, 2);

    assert!(!h.app.profile.is_completed("rust", "rust.p0.setup"));
    let key = ("rust".to_string(), "rust.p0.setup".to_string());
    assert_eq!(h.app.quiz_history[&key].score.correct, 3);
    assert!(screen_text(&h.app).contains("Last try: 3/5"));
}

#[test]
fn a_failed_quiz_lists_what_to_reread_and_opens_again_after_a_pause() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p0.setup");
    h.app.start_lesson_quiz();
    let session = h.app.quiz.as_mut().unwrap();
    while session.score().is_none() {
        let QuestionKind::SingleChoice { options, answer } = session.question().kind.clone() else {
            session.type_char('?');
            session.confirm();
            session.confirm();
            continue;
        };
        session.choose((answer + 1) % options.len() + 1);
        session.confirm();
    }
    let finished = screen_text(&h.app);
    assert!(finished.contains("Reread these points"), "{finished}");
    assert!(finished.contains("opens again in 10 minutes"), "{finished}");

    h.app.close_finished_quiz();
    let outcome = h.app.status_message.clone().unwrap();
    assert!(outcome.contains("Reread:"), "{outcome}");

    h.app.start_lesson_quiz();
    assert!(h.app.quiz.is_none(), "the retry waits for the pause");
    let refusal = h.app.status_message.clone().unwrap();
    assert!(refusal.contains("opens again at"), "{refusal}");
    assert!(refusal.contains("reread:"), "{refusal}");

    let key = ("rust".to_string(), "rust.p0.setup".to_string());
    h.app.quiz_history.get_mut(&key).unwrap().taken_at -= chrono::Duration::minutes(11);
    h.app.start_lesson_quiz();
    assert!(h.app.quiz.is_some(), "after the pause the quiz opens");
}

#[test]
fn leaving_a_quiz_with_esc_records_nothing() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p0.setup");
    h.app.start_lesson_quiz();

    h.app.abandon_quiz();

    assert!(h.app.quiz.is_none());
    assert!(h.app.quiz_history.is_empty());
}

#[test]
fn leaving_a_quiz_after_an_answer_counts_as_a_failed_attempt() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p0.setup");
    h.app.start_lesson_quiz();
    // One answer: its explanation is on screen, so leaving now is an attempt.
    let session = h.app.quiz.as_mut().unwrap();
    match session.question().kind.clone() {
        QuestionKind::SingleChoice { answer, .. } => session.choose(answer + 1),
        QuestionKind::Text { answers } => {
            answers[0].chars().for_each(|c| session.type_char(c));
            session.confirm();
        }
    }

    h.app.abandon_quiz();

    let key = ("rust".to_string(), "rust.p0.setup".to_string());
    let attempt = h.app.quiz_history.get(&key).expect("the attempt is stored");
    assert!(!attempt.score.passed);
    assert_eq!(attempt.score.correct, 1);
    assert!(
        status(&h.app).contains("counts as an attempt"),
        "{}",
        status(&h.app)
    );
    assert!(!h.app.profile.is_completed("rust", "rust.p0.setup"));
    h.app.start_lesson_quiz();
    assert!(h.app.quiz.is_none(), "the retry pause applies");
}

#[test]
fn a_save_during_a_check_is_checked_when_that_check_finishes() {
    let mut h = harness(
        memory_store(),
        Mode::Learner,
        FakeRunner::returning(&[CheckOutcome::TestsFailed, CheckOutcome::TestsFailed]),
    );
    let changed = h
        .workspace
        .path()
        .join("rust/p1/control-flow-workout/src/lib.rs");

    h.app.on_workspace_change(&changed);
    h.app.on_workspace_change(&changed);
    h.app.on_workspace_change(&changed);
    assert_eq!(h.app.checks.pending(), 1, "the folder waits once");

    let first = h.app.checks.wait().unwrap();
    h.app.finish_check(first);
    assert_eq!(
        h.app.checks.start_pending().map(|target| target.node_id),
        Some("rust.p1.control-flow-workout".to_string())
    );
    assert!(h.app.checks.wait().is_some());
    assert_eq!(h.app.checks.pending(), 0);
}

#[test]
fn a_lesson_without_document_and_quiz_is_under_construction() {
    // Every track in the catalogue is complete, so take a real lesson's quiz away.
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    let rust = h.app.catalog.track_index("rust").unwrap();
    let setup = h.app.catalog.tracks[rust]
        .phases
        .iter_mut()
        .flat_map(|phase| phase.nodes.iter_mut())
        .find(|node| node.id == "rust.p0.setup")
        .unwrap();
    setup.quiz = None;
    select(&mut h.app, "rust.p0.setup");

    h.app.activate_selected();

    assert!(h.app.quiz.is_none());
    assert!(
        h.app
            .status_message
            .as_deref()
            .unwrap()
            .contains("Under construction")
    );
    assert!(screen_text(&h.app).contains("Under construction"));
}

#[test]
fn the_next_phase_stays_locked_until_the_current_one_is_finished() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    pass_lesson(&mut h.app, "rust.p0.setup");
    select(&mut h.app, "rust.p1.variables-mutability");

    h.app.start_lesson_quiz();

    // hello-dojo (P0) is not done yet: the quiz is practice and completes nothing.
    assert!(h.app.quiz.as_ref().unwrap().practice);
    take_quiz(&mut h.app, 0);
    assert!(
        !h.app
            .profile
            .is_completed("rust", "rust.p1.variables-mutability")
    );
    assert!(
        h.app
            .status_message
            .as_deref()
            .unwrap()
            .contains("Nothing was recorded")
    );
}

#[test]
fn dev_mode_can_undo_and_shows_its_badge() {
    let mut h = harness(memory_store(), Mode::Dev, FakeRunner::returning(&[]));
    let (track_id, node_id) = selected_ids(&h.app);

    h.app.toggle_selected();
    h.app.toggle_selected();

    assert!(!h.app.profile.is_completed(&track_id, &node_id));
    assert!(screen_text(&h.app).contains("DEV MODE"));
}

#[test]
fn first_run_saves_settings_so_the_store_is_no_longer_empty() {
    let dir = TempDir::new().unwrap();
    let db = dir.path().join("dojo.db");
    harness(
        SqliteStore::open(&db).unwrap(),
        Mode::Learner,
        FakeRunner::returning(&[]),
    );

    assert!(
        SqliteStore::open(&db)
            .unwrap()
            .load_settings()
            .unwrap()
            .is_some()
    );
}

#[test]
fn a_kata_must_be_started_before_checking() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p0.hello-dojo");

    h.app.check_selected();

    assert!(
        h.app
            .status_message
            .as_deref()
            .unwrap()
            .contains("start this kata first")
    );
    assert!(screen_text(&h.app).contains("How to start"));
}

#[test]
fn learner_cannot_tick_a_kata() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    pass_lesson(&mut h.app, "rust.p0.setup");
    select(&mut h.app, "rust.p0.hello-dojo");

    h.app.toggle_selected();

    assert!(!h.app.profile.is_completed("rust", "rust.p0.hello-dojo"));
    assert!(
        h.app
            .status_message
            .as_deref()
            .unwrap()
            .contains("passing its checks")
    );
}

#[test]
fn failing_then_passing_check_completes_the_kata_and_commits_it() {
    let mut h = harness(
        memory_store(),
        Mode::Learner,
        FakeRunner::returning(&[CheckOutcome::TestsFailed, CheckOutcome::Passed]),
    );
    init_repo(h.workspace.path());
    pass_lesson(&mut h.app, "rust.p0.setup");
    select(&mut h.app, "rust.p0.hello-dojo");

    h.app.activate_selected();
    let kata_dir = h.workspace.path().join("rust/p0/hello-dojo");
    assert!(kata_dir.join("src/lib.rs").is_file(), "starter copied");

    run_check(&mut h.app);
    assert!(!h.app.profile.is_completed("rust", "rust.p0.hello-dojo"));
    let screen = screen_text(&h.app);
    assert!(
        screen.contains("left: 1 right: 2"),
        "failure details shown: {screen}"
    );
    assert!(screen.contains("1 attempt"), "{screen}");

    run_check(&mut h.app);
    assert!(h.app.profile.is_completed("rust", "rust.p0.hello-dojo"));
    assert!(h.app.status_message.as_deref().unwrap().contains("+100 XP"));
    assert_eq!(
        git(h.workspace.path(), &["log", "-1", "--format=%s"]),
        "rust/p0/hello-dojo: passed (2/2 tests passed)"
    );
    let key = ("rust".to_string(), "rust.p0.hello-dojo".to_string());
    assert_eq!(h.app.check_history[&key].1, 2);
}

#[test]
fn f_opens_a_practice_kata_whose_pass_gives_practice_xp_once() {
    let mut h = harness(
        memory_store(),
        Mode::Learner,
        FakeRunner::returning(&[
            CheckOutcome::TestsFailed,
            CheckOutcome::Passed,
            CheckOutcome::Passed,
        ]),
    );
    init_repo(h.workspace.path());
    select(&mut h.app, "rust.p1.control-flow-workout");
    assert!(screen_text(&h.app).contains("Practice: 0 of 1 passed"));

    h.app.start_practice();
    let dir = h
        .workspace
        .path()
        .join("rust/practice/p1-control-flow-workout-match-and-borrow");
    assert!(dir.join("README.md").is_file(), "statement written");
    assert!(dir.join("src/lib.rs").is_file(), "starter copied");
    assert!(
        h.app
            .status_message
            .as_deref()
            .unwrap()
            .contains("+25 practice XP"),
        "{:?}",
        h.app.status_message
    );

    let practice = "rust.p1.control-flow-workout.practice.match-and-borrow";
    let save = |h: &mut Harness| {
        h.app.quiet_kata = None;
        h.app.on_workspace_change(&dir.join("src/lib.rs"));
        assert!(h.app.is_checking("rust", practice));
        let finished = h.app.checks.wait().unwrap();
        h.app.finish_check(finished);
    };
    save(&mut h);
    assert_eq!(h.app.profile.practice_xp, 0);

    save(&mut h);
    assert_eq!(h.app.profile.practice_xp, 25);
    assert!(h.app.profile.practice_done(practice));
    assert!(
        !h.app
            .profile
            .is_completed("rust", "rust.p1.control-flow-workout"),
        "practice never completes the node"
    );
    assert_eq!(h.app.profile.total_xp, 0);
    assert!(
        git(h.workspace.path(), &["log", "-1", "--format=%s"])
            .starts_with("rust/practice/p1-control-flow-workout-match-and-borrow: passed")
    );
    assert!(screen_text(&h.app).contains("Practice: 1 of 1 passed"));

    save(&mut h);
    assert_eq!(h.app.profile.practice_xp, 25, "practice XP is given once");
    assert!(
        h.app
            .status_message
            .as_deref()
            .unwrap()
            .contains("Already passed")
    );
}

#[test]
fn f_explains_when_there_is_no_practice_kata() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p0.setup");
    h.app.start_practice();
    assert!(
        h.app
            .status_message
            .as_deref()
            .unwrap()
            .contains("belong to katas")
    );

    // The content gives every kata a practice kata, so this one loses its own first.
    let go = h.app.catalog.track_index("go").unwrap();
    for phase in &mut h.app.catalog.tracks[go].phases {
        for node in &mut phase.nodes {
            node.remedial.clear();
        }
    }
    select(&mut h.app, "go.p0.hello-dojo");
    h.app.start_practice();
    assert!(
        h.app
            .status_message
            .as_deref()
            .unwrap()
            .contains("No practice kata")
    );
}

const CALCULATOR: &str = "rust.sidequest.terminal-calculator";

fn status(app: &App) -> &str {
    app.status_message.as_deref().unwrap_or_default()
}

#[test]
fn a_locked_sidequest_says_what_is_missing_and_ignores_saves() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p0.setup");
    assert!(screen_text(&h.app).contains("⚔ Sidequests"));

    h.app.open_sidequests();
    assert_eq!(h.app.screen, Screen::Sidequests);
    let screen = screen_text(&h.app);
    assert!(screen.contains("Terminal calculator"), "{screen}");
    assert!(screen.contains("Missing: Checkpoint 1 of Rust"), "{screen}");

    h.app.start_sidequest();
    assert!(status(&h.app).contains("is locked"), "{}", status(&h.app));
    let dir = h
        .workspace
        .path()
        .join("rust/sidequests/terminal-calculator");
    assert!(!dir.exists(), "a locked sidequest creates no folder");

    std::fs::create_dir_all(dir.join("src")).unwrap();
    std::fs::write(dir.join("src/main.rs"), "fn main() {}").unwrap();
    h.app.on_workspace_change(&dir.join("src/main.rs"));
    assert!(h.app.checks.running().is_none(), "no check while locked");

    h.app.close_sidequests();
    assert_eq!(h.app.screen, Screen::TrackView);
}

#[test]
fn a_on_a_sidequest_writes_a_design_review_prompt_with_its_files() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    init_repo(h.workspace.path());
    select(&mut h.app, "rust.p0.setup");
    h.app
        .profile
        .apply(&dojo_core::ProgressEvent::NodeCompleted {
            track_id: "rust".into(),
            node_id: "rust.p1.checkpoint".into(),
            xp: 0,
            on: App::today(),
        });
    h.app.open_sidequests();
    assert_eq!(h.app.selected_sidequest().unwrap().id, CALCULATOR);

    h.app.review_selected_sidequest();
    assert!(
        status(&h.app).contains("Start the sidequest first"),
        "{}",
        status(&h.app)
    );

    h.app.start_sidequest();
    h.app.review_selected_sidequest();
    assert!(
        status(&h.app).contains("Review prompt"),
        "{}",
        status(&h.app)
    );
    assert!(
        status(&h.app).contains("Attach: src/main.rs"),
        "{}",
        status(&h.app)
    );
    let prompt = std::fs::read_to_string(h.app.prompt_path(CALCULATOR)).unwrap();
    assert!(
        prompt.contains("Sidequest N1: Terminal calculator"),
        "{prompt}"
    );
    assert!(
        prompt.contains("1. Numbers and the four operators (open)"),
        "{prompt}"
    );
    assert!(
        !prompt.contains("2. Parentheses"),
        "later stages stay hidden: {prompt}"
    );
    assert!(prompt.contains("- `src/main.rs`"), "{prompt}");
}

#[test]
fn a_sidequest_opens_its_stages_one_at_a_time_and_earns_its_badge() {
    let mut h = harness(
        memory_store(),
        Mode::Learner,
        FakeRunner::returning(&[
            CheckOutcome::TestsFailed,
            CheckOutcome::Passed,
            CheckOutcome::Passed,
            CheckOutcome::Passed,
            CheckOutcome::Passed,
        ]),
    );
    init_repo(h.workspace.path());
    select(&mut h.app, "rust.p0.setup");
    h.app
        .profile
        .apply(&dojo_core::ProgressEvent::NodeCompleted {
            track_id: "rust".into(),
            node_id: "rust.p1.checkpoint".into(),
            xp: 0,
            on: App::today(),
        });
    let track_xp = h.app.profile.total_xp;

    h.app.open_sidequests();
    assert_eq!(h.app.selected_sidequest().unwrap().id, CALCULATOR);
    h.app.start_sidequest();
    let dir = h
        .workspace
        .path()
        .join("rust/sidequests/terminal-calculator");
    assert!(dir.join("Cargo.toml").is_file(), "{}", status(&h.app));
    assert!(dir.join("src/main.rs").is_file());
    let readme = || std::fs::read_to_string(dir.join("README.md")).unwrap();
    assert!(readme().contains("Stage 1 of 3: Numbers and the four operators"));
    assert!(
        !readme().contains("Stage 2 of 3"),
        "later stages stay hidden"
    );

    let save = |h: &mut Harness, stage: &str| {
        h.app.quiet_kata = None;
        h.app.on_workspace_change(&dir.join("src/main.rs"));
        assert!(
            h.app.is_checking("rust", &format!("{CALCULATOR}.{stage}")),
            "{}",
            status(&h.app)
        );
        let finished = h.app.checks.wait().unwrap();
        h.app.finish_check(finished);
    };

    save(&mut h, "arithmetic");
    assert_eq!(
        h.app.profile.sidequest_xp, 0,
        "a failing check earns nothing"
    );
    assert!(screen_text(&h.app).contains("Last check: 1/2 tests passed"));

    save(&mut h, "arithmetic");
    assert_eq!(h.app.profile.sidequest_xp, 30);
    assert!(
        status(&h.app).contains("Stage 2 of 3 opened"),
        "{}",
        status(&h.app)
    );
    assert!(readme().contains("✓ Stage 1 of 3"));
    assert!(readme().contains("Stage 2 of 3: Parentheses"));
    assert!(
        git(h.workspace.path(), &["log", "-1", "--format=%s"])
            .starts_with("rust/sidequests/terminal-calculator: passed")
    );

    save(&mut h, "parentheses-and-errors");
    save(&mut h, "repl");
    assert!(
        status(&h.app).contains("Badge earned"),
        "{}",
        status(&h.app)
    );
    let quest = h.app.catalog.sidequest(CALCULATOR).unwrap().clone();
    assert!(quest.is_done(&h.app.profile));
    assert_eq!(h.app.profile.sidequest_xp, 90);
    assert_eq!(
        h.app.profile.total_xp, track_xp,
        "sidequests never give track XP"
    );
    assert!(
        !h.app.profile.is_completed("rust", "rust.p2.checkpoint"),
        "and complete no node"
    );
    assert!(screen_text(&h.app).contains("🏅"));

    // Saving again re-checks the last stage and gives nothing more.
    save(&mut h, "repl");
    assert!(status(&h.app).contains("no more XP"), "{}", status(&h.app));
    assert_eq!(h.app.profile.sidequest_xp, 90);
}

#[test]
fn passed_stages_survive_a_restart() {
    let dir = TempDir::new().unwrap();
    let path = dir.path().join("dojo.db");
    {
        let mut store = SqliteStore::open(&path).unwrap();
        store
            .append_event(&dojo_core::ProgressEvent::SidequestStagePassed {
                track_id: "rust".into(),
                stage_id: format!("{CALCULATOR}.arithmetic"),
                xp: 30,
                on: App::today(),
            })
            .unwrap();
    }
    let h = harness(
        SqliteStore::open(&path).unwrap(),
        Mode::Learner,
        FakeRunner::returning(&[]),
    );
    let quest = h.app.catalog.sidequest(CALCULATOR).unwrap();
    assert_eq!(quest.current_stage(&h.app.profile), Some(1));
    assert_eq!(h.app.profile.sidequest_xp, 30);
}

#[test]
fn s_explains_a_track_without_sidequests() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    // Every track has sidequests now: take Design Patterns' away to see the message.
    h.app.catalog.sidequests.retain(|quest| {
        quest.track_id != "design-patterns"
            && !quest
                .requires
                .iter()
                .any(|need| need.track == "design-patterns")
    });
    select(&mut h.app, "design-patterns.p0.why-patterns");
    h.app.open_sidequests();
    assert_eq!(h.app.screen, Screen::TrackView);
    assert!(
        status(&h.app).contains("No sidequests for Design Patterns"),
        "{}",
        status(&h.app)
    );
}

#[test]
fn creating_a_kata_folder_does_not_trigger_a_check() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p0.hello-dojo");
    h.app.activate_selected();

    h.app
        .on_workspace_change(&h.workspace.path().join("rust/p0/hello-dojo/src/lib.rs"));

    assert!(!h.app.is_checking("rust", "rust.p0.hello-dojo"));
}

#[test]
fn saving_a_file_in_a_kata_folder_starts_its_check() {
    let mut h = harness(
        memory_store(),
        Mode::Learner,
        FakeRunner::returning(&[CheckOutcome::TestsFailed]),
    );
    let changed = h
        .workspace
        .path()
        .join("rust/p1/control-flow-workout/src/lib.rs");

    h.app.on_workspace_change(&changed);

    assert!(h.app.is_checking("rust", "rust.p1.control-flow-workout"));
    let finished = h.app.checks.wait().unwrap();
    assert_eq!(finished.target.node_id, "rust.p1.control-flow-workout");
}

#[test]
fn enter_on_a_lesson_opens_its_document_and_on_a_kata_its_folder_with_the_statement() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p0.setup");

    h.app.activate_selected();
    assert!(h.app.quiz.is_none(), "Enter no longer starts the quiz");
    assert!(
        h.app
            .status_message
            .as_deref()
            .unwrap()
            .contains("no-editor-in-tests")
    );

    select(&mut h.app, "rust.p0.hello-dojo");
    h.app.activate_selected();
    let statement =
        std::fs::read_to_string(h.workspace.path().join("rust/p0/hello-dojo/README.md")).unwrap();
    assert!(statement.contains("greet"));
    assert!(
        h.app
            .status_message
            .as_deref()
            .unwrap()
            .contains("Kata folder created")
    );
}

#[test]
fn q_on_a_kata_explains_that_only_lessons_have_quizzes() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    pass_lesson(&mut h.app, "rust.p0.setup");
    select(&mut h.app, "rust.p0.hello-dojo");

    h.app.start_lesson_quiz();

    assert!(h.app.quiz.is_none());
    assert!(
        h.app
            .status_message
            .as_deref()
            .unwrap()
            .contains("Only lessons")
    );
}

fn tool_requirement(command: &str, required: bool) -> dojo_core::Requirement {
    dojo_core::Requirement {
        name: command.into(),
        why: "needed for this step".into(),
        required,
        kind: dojo_core::RequirementKind::Tool {
            command: command.into(),
            min_version: None,
            install_hint: format!("install {command}"),
        },
    }
}

/// The real catalog with the Rust track's requirements replaced by `requirements`.
fn harness_requiring(requirements: Vec<dojo_core::Requirement>) -> Harness {
    let environment = Environment::new(Editor::new("explorer"), Path::new("runner-images"));
    let mut h = harness_with(
        memory_store(),
        Mode::Learner,
        FakeRunner::returning(&[]),
        Some(environment),
    );
    let rust = h.app.catalog.track_index("rust").unwrap();
    h.app.catalog.tracks[rust].requirements = requirements;
    for phase in &mut h.app.catalog.tracks[rust].phases {
        for node in &mut phase.nodes {
            node.requirements.clear();
        }
    }
    h
}

fn wait_for_setup(app: &mut App) {
    for _ in 0..200 {
        app.poll_setup();
        if app
            .setup
            .as_ref()
            .is_none_or(|session| session.busy.is_none())
        {
            return;
        }
        std::thread::sleep(std::time::Duration::from_millis(20));
    }
    panic!("setup did not finish");
}

#[test]
fn a_missing_required_tool_stops_the_step_until_it_is_installed() {
    let mut h = harness_requiring(vec![tool_requirement("no-such-tool-xyz", true)]);
    select(&mut h.app, "rust.p0.setup");

    h.app.activate_selected();
    wait_for_setup(&mut h.app);

    assert_eq!(h.app.screen, Screen::Setup);
    let screen = screen_text(&h.app);
    assert!(screen.contains("Prepare"), "{screen}");
    assert!(screen.contains("install no-such-tool-xyz"), "{screen}");
    h.app.setup_continue();
    assert_eq!(
        h.app.screen,
        Screen::Setup,
        "Enter does nothing while something required is missing"
    );
}

#[test]
fn when_everything_is_installed_the_step_opens_by_itself_and_is_not_checked_again() {
    let mut h = harness_requiring(vec![tool_requirement("cargo", true)]);
    select(&mut h.app, "rust.p0.setup");

    h.app.activate_selected();
    wait_for_setup(&mut h.app);

    assert_eq!(h.app.screen, Screen::TrackView);
    assert!(h.app.status_message.as_deref().unwrap().contains("lesson"));
    h.app.activate_selected();
    assert!(h.app.setup.is_none(), "cleared for the rest of the session");
}

#[test]
fn a_missing_optional_tool_shows_the_setup_but_lets_the_learner_continue() {
    let mut h = harness_requiring(vec![
        tool_requirement("cargo", true),
        tool_requirement("no-such-tool-xyz", false),
    ]);
    select(&mut h.app, "rust.p0.setup");

    h.app.activate_selected();
    wait_for_setup(&mut h.app);
    assert_eq!(h.app.screen, Screen::Setup);

    h.app.setup_continue();

    assert_eq!(h.app.screen, Screen::TrackView);
}

/// Records every node of the Rust track before `phase` (and of `phase` except its
/// checkpoint) as completed, so a test can start at that checkpoint.
fn complete_up_to_checkpoint(app: &mut App, phase: &str) {
    let checkpoint = format!("rust.{phase}.checkpoint");
    let rust = app.catalog.track("rust").unwrap().clone();
    let last = rust
        .phases
        .iter()
        .position(|p| p.nodes.iter().any(|node| node.id == checkpoint))
        .unwrap();
    let events: Vec<_> = rust.phases[..=last]
        .iter()
        .flat_map(|p| p.nodes.iter())
        .filter(|node| node.id != checkpoint)
        .map(|node| dojo_core::ProgressEvent::NodeCompleted {
            track_id: "rust".into(),
            node_id: node.id.clone(),
            xp: node.xp,
            on: App::today(),
        })
        .collect();
    events.into_iter().for_each(|event| app.record(event));
}

#[test]
fn a_checkpoint_needs_both_its_quiz_and_its_kata() {
    let mut h = harness(
        memory_store(),
        Mode::Learner,
        FakeRunner::returning(&[CheckOutcome::Passed]),
    );
    complete_up_to_checkpoint(&mut h.app, "p1");
    select(&mut h.app, "rust.p1.checkpoint");
    let screen = screen_text(&h.app);
    assert!(
        screen.contains("pass the quiz [Q] and the integration kata"),
        "{screen}"
    );

    h.app.start_lesson_quiz();
    take_quiz(&mut h.app, 0);
    assert!(!h.app.profile.is_completed("rust", "rust.p1.checkpoint"));
    assert!(
        h.app
            .status_message
            .as_deref()
            .unwrap()
            .contains("integration kata"),
        "{:?}",
        h.app.status_message
    );

    h.app.activate_selected();
    run_check(&mut h.app);
    assert!(h.app.profile.is_completed("rust", "rust.p1.checkpoint"));
    let message = h.app.status_message.clone().unwrap();
    assert!(message.contains("+300 XP"), "{message}");
    assert!(
        message.contains("🧭 Next:"),
        "closing a phase points at the next step: {message}"
    );
}

#[test]
fn a_checkpoint_stays_locked_until_its_phase_is_done() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p1.checkpoint");

    h.app.start_lesson_quiz();

    assert!(
        h.app.quiz.as_ref().unwrap().practice,
        "only practice before the phase is done"
    );
    take_quiz(&mut h.app, 0);
    assert!(!h.app.profile.is_completed("rust", "rust.p1.checkpoint"));
}

/// Answers the open placement test, right while `right(phase)` says so, until it ends.
fn answer_placement(app: &mut App, right: impl Fn(&str) -> bool) {
    use crate::placement_flow::PlacementStage;
    for _ in 0..100 {
        let Some(PlacementStage::Asking { session, .. }) = app.placement.as_ref().map(|f| &f.stage)
        else {
            return;
        };
        let item = session.current().unwrap().clone();
        match (item.question.kind, right(&item.phase)) {
            (QuestionKind::SingleChoice { answer, .. }, true) => app.placement_choose(answer + 1),
            (QuestionKind::SingleChoice { .. }, false) => app.placement_choose(0),
            (QuestionKind::Text { answers }, true) => {
                answers[0].chars().for_each(|c| app.placement_type(c));
                app.placement_confirm();
            }
            (QuestionKind::Text { .. }, false) => app.placement_confirm(),
        }
    }
    panic!("the placement test did not end");
}

#[test]
fn never_used_it_places_nothing_out() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p0.setup");
    h.app.start_placement();
    assert!(screen_text(&h.app).contains("How familiar are you with Rust?"));

    h.app.placement_choose(1);
    h.app.placement_confirm();

    assert!(h.app.placement.is_none());
    assert!(!h.app.profile.is_placed_out("rust", "rust.p0.setup"));
    assert!(h.app.profile.can_take_placement(h.app.active_track()));
}

#[test]
fn a_strong_learner_skips_to_the_belt_exam_and_passing_it_confirms_every_skip() {
    let mut h = harness(
        memory_store(),
        Mode::Learner,
        FakeRunner::returning(&[CheckOutcome::Passed]),
    );
    select(&mut h.app, "rust.p0.setup");
    h.app.start_placement();
    h.app.placement_choose(2);
    answer_placement(&mut h.app, |phase| phase != "p4");
    let screen = screen_text(&h.app);
    assert!(screen.contains("Belt Exam"), "{screen}");
    h.app.placement_confirm();

    let profile = &h.app.profile;
    assert!(profile.is_placed_out("rust", "rust.p1.checkpoint"));
    assert!(profile.is_placed_out("rust", "rust.p3.lifetimes"));
    assert!(!profile.is_placed_out("rust", "rust.p4.advanced-traits"));
    assert!(!profile.is_placed_out("rust", "rust.p5.async-tokio"));
    assert_eq!(profile.belt_exam("rust"), Some("rust.p3.checkpoint"));
    assert_eq!(profile.total_xp, 0);
    assert!(!profile.can_take_placement(h.app.active_track()));
    let track = h.app.active_track().clone();
    assert!(!profile.is_unlocked(&track, track.node("rust.p4.advanced-traits").unwrap()));

    select(&mut h.app, "rust.p3.checkpoint");
    h.app.start_lesson_quiz();
    take_quiz(&mut h.app, 0);
    h.app.activate_selected();
    run_check(&mut h.app);

    let message = h.app.status_message.clone().unwrap();
    assert!(message.contains("Belt Exam passed"), "{message}");
    assert!(h.app.profile.is_completed("rust", "rust.p3.lifetimes"));
    assert!(!h.app.profile.is_placed_out("rust", "rust.p1.checkpoint"));
    let skipped_xp: u32 = track
        .nodes()
        .filter(|node| h.app.profile.is_completed("rust", &node.id))
        .map(|node| node.xp)
        .sum();
    assert_eq!(h.app.profile.total_xp, skipped_xp);
}

#[test]
fn a_failed_belt_exam_quiz_sends_the_missed_skills_back() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p0.setup");
    h.app.start_placement();
    h.app.placement_choose(2);
    answer_placement(&mut h.app, |phase| phase == "p1");
    h.app.placement_confirm();
    assert_eq!(h.app.profile.belt_exam("rust"), Some("rust.p1.checkpoint"));

    select(&mut h.app, "rust.p1.checkpoint");
    h.app.start_lesson_quiz();
    take_quiz(&mut h.app, 8);

    let message = h.app.status_message.clone().unwrap();
    assert!(message.contains("Back to study"), "{message}");
    assert!(!h.app.profile.is_placed_out("rust", "rust.p1.collections"));
    let track = h.app.active_track().clone();
    assert!(
        !h.app
            .profile
            .is_unlocked(&track, track.node("rust.p1.checkpoint").unwrap())
    );
}

#[test]
fn esc_leaves_the_placement_test_without_recording_anything() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p0.setup");
    h.app.start_placement();
    h.app.placement_choose(2);
    h.app.cancel_placement();

    assert!(h.app.placement.is_none());
    assert!(h.app.profile.can_take_placement(h.app.active_track()));
}

#[test]
fn hints_open_one_at_a_time_and_lower_the_kata_xp() {
    let mut h = harness(
        memory_store(),
        Mode::Learner,
        FakeRunner::returning(&[CheckOutcome::Passed]),
    );
    pass_lesson(&mut h.app, "rust.p0.setup");
    select(&mut h.app, "rust.p0.hello-dojo");
    h.app.status_message = None;
    assert!(screen_text(&h.app).contains("[H] Hint 1/3"));

    h.app.reveal_hint();
    assert!(
        h.app
            .status_message
            .as_deref()
            .unwrap()
            .contains("Hint 1 of 3 is open in the kata panel (the kata now gives 90 XP)")
    );
    h.app.reveal_hint();
    let screen = screen_text(&h.app);
    assert!(screen.contains("Hints: 2 of 3 open"), "{screen}");
    assert!(screen.contains("Trim first, then decide"), "{screen}");

    h.app.activate_selected();
    run_check(&mut h.app);
    assert!(h.app.profile.is_completed("rust", "rust.p0.hello-dojo"));
    assert_eq!(h.app.profile.earned_xp("rust", "rust.p0.hello-dojo"), 80);
    assert!(h.app.status_message.as_deref().unwrap().contains("+80 XP"));
}

#[test]
fn due_questions_are_reviewed_with_r_and_their_answers_recorded() {
    let mut store = memory_store();
    let three_days_ago = App::today() - chrono::Days::new(3);
    store
        .append_event(&dojo_core::ProgressEvent::NodeCompleted {
            track_id: "rust".into(),
            node_id: "rust.p0.setup".into(),
            xp: 100,
            on: three_days_ago,
        })
        .unwrap();
    let mut h = harness(store, Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p0.setup");
    let track = h.app.active_track();
    let due = h.app.profile.due_reviews(track, App::today()).len();
    assert!(due > 0);
    h.app.status_message = None;
    assert!(screen_text(&h.app).contains(&format!("2 Review ·{due}")));

    // The Review tab lists every track with questions due today.
    h.app.open_tab(crate::settings_actions::Tab::Review);
    assert_eq!(h.app.screen, Screen::Reviews);
    assert!(screen_text(&h.app).contains(&format!("{due} due")));
    h.app.reviews_enter();
    assert_eq!(h.app.screen, Screen::Quiz);
    assert!(screen_text(&h.app).contains("Review: Rust"));
    take_quiz(&mut h.app, 1);

    assert_eq!(h.app.screen, Screen::TrackView);
    let message = h.app.status_message.clone().unwrap();
    assert!(
        message.contains(&format!("{}/{due} right", due - 1)),
        "{message}"
    );
    assert_eq!(
        h.app.profile.practice_xp,
        (due as u32 - 1) * dojo_core::review::REVIEW_XP
    );
    assert_eq!(h.app.profile.total_xp, 100, "practice XP is kept apart");
    let track = h.app.active_track();
    assert!(
        h.app.profile.due_reviews(track, App::today()).is_empty(),
        "the missed one comes back tomorrow"
    );
    let reviews = h
        .app
        .store
        .load_events()
        .unwrap()
        .into_iter()
        .filter(|event| matches!(event, dojo_core::ProgressEvent::ReviewAnswered { .. }))
        .count();
    assert_eq!(reviews, due);

    h.app.start_review();
    assert!(
        h.app
            .status_message
            .as_deref()
            .unwrap()
            .starts_with("🔁 Nothing to review today. Next review:")
    );
}

#[test]
fn the_track_selector_marks_the_tracks_of_the_target_career() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    h.app.open_selector();
    let screen = screen_text(&h.app);
    assert!(!screen.contains("career stage"), "{screen}");

    h.app.profile.settings.target_career = Some("rust-systems-engineer".into());
    let screen = screen_text(&h.app);
    assert!(
        screen.contains("Rust Systems Engineer (8 tracks)"),
        "{screen}"
    );
    let mut terminal = Terminal::new(TestBackend::new(160, 80)).unwrap();
    terminal.draw(|frame| render(frame, &h.app)).unwrap();
    let buffer = terminal.backend().buffer().clone();
    let rows: Vec<String> = (0..buffer.area.height)
        .map(|y| {
            (0..buffer.area.width)
                .map(|x| buffer[(x, y)].symbol())
                .collect()
        })
        .collect();
    let row = |name: &str| {
        rows.iter()
            .find(|row| row.contains(name) && row.contains("nodes ("))
            .cloned()
            .unwrap_or_else(|| panic!("no row for {name}"))
    };
    assert!(row("Git & GitHub").contains("career stage 2"), "{screen}");
    assert!(row("Rust ").contains("career stage 1"), "{screen}");
    assert!(!row("Java ").contains("career stage"), "{screen}");
}

#[test]
fn the_career_screen_sets_a_target_that_steers_the_next_steps() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p0.setup");
    h.app.status_message = None;
    assert!(screen_text(&h.app).contains("4 Career"));

    h.app.open_careers();
    assert_eq!(h.app.screen, Screen::Career);
    let rust_path = h
        .app
        .catalog
        .careers
        .iter()
        .position(|career| career.id == "rust-systems-engineer")
        .expect("the Rust career exists");
    while h.app.career_cursor != rust_path {
        h.app.career_down();
    }
    h.app.toggle_target_career();
    assert_eq!(
        h.app.profile.settings.target_career.as_deref(),
        Some("rust-systems-engineer")
    );
    let saved = h.app.store.load_settings().unwrap().unwrap();
    assert_eq!(
        saved.target_career.as_deref(),
        Some("rust-systems-engineer")
    );

    let screen = screen_text(&h.app);
    assert!(screen.contains("Career paths"), "{screen}");
    assert!(screen.contains("Rust up to P2"), "{screen}");
    assert!(screen.contains("Next steps"), "{screen}");
    let first = h.app.recommendations().into_iter().next().unwrap();
    assert_eq!(
        first.node_id, "rust.p0.setup",
        "the first open node of the needed track"
    );
    assert!(first.reasons.contains(&dojo_core::Reason::CareerGap));

    h.app.toggle_target_career();
    assert_eq!(
        h.app.profile.settings.target_career, None,
        "Enter again clears it"
    );
    h.app.close_careers();
    assert_eq!(h.app.screen, Screen::TrackView);
}

#[test]
fn a_on_a_lesson_opens_answer_md_then_a_self_check_against_the_criteria() {
    use crate::interview_sim::Rating;
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p0.setup");
    let criteria = h
        .app
        .catalog
        .track("rust")
        .and_then(|track| track.node("rust.p0.setup"))
        .and_then(|node| node.exercise.clone())
        .expect("the lesson has an exercise")
        .criteria;
    assert!(criteria.len() >= 2);

    h.app.ai_review_prompt();
    let answer_file = h.workspace.path().join("rust/p0/setup/ANSWER.md");
    let template = std::fs::read_to_string(&answer_file).expect("ANSWER.md created");
    assert!(template.contains(crate::review_prompt::ANSWER_MARKER));
    assert!(
        !template.contains(&criteria[0]),
        "the criteria stay hidden until the answer is written"
    );
    assert!(
        h.app
            .status_message
            .as_deref()
            .unwrap()
            .contains("ANSWER.md")
    );
    assert_eq!(h.app.screen, Screen::TrackView);

    std::fs::write(
        &answer_file,
        format!("{template}cargo build compiles the crate.\n"),
    )
    .unwrap();
    h.app.ai_review_prompt();
    assert_eq!(h.app.screen, Screen::ExerciseReview);
    let review = h.app.exercise_review.clone().expect("self-check open");
    assert_eq!(review.answer, "cargo build compiles the crate.");
    assert_eq!(review.criteria, criteria);
    let text = screen_text(&h.app);
    assert!(text.contains("A good answer covers"), "{text}");
    assert!(text.contains("Point 1/"), "{text}");

    h.app.exercise_review_rate(Rating::Covered);
    h.app.exercise_review_rate(Rating::Partly);
    h.app.exercise_review_undo();
    h.app.exercise_review_rate(Rating::Missed);
    for _ in 2..criteria.len() {
        h.app.exercise_review_rate(Rating::Covered);
    }
    h.app.exercise_review_rate(Rating::Missed);
    let review = h.app.exercise_review.clone().unwrap();
    assert!(review.done());
    assert_eq!(
        review.ratings.len(),
        criteria.len(),
        "no rating past the end"
    );
    assert_eq!(review.to_improve(), vec![(&criteria[1], Rating::Missed)]);
    let text = screen_text(&h.app);
    assert!(text.contains("Add to your answer"), "{text}");

    h.app.exercise_review_prompt();
    let prompt_file = h.workspace.path().join(".dojo/prompts/rust.p0.setup.md");
    let prompt = std::fs::read_to_string(&prompt_file).expect("prompt saved");
    assert!(prompt.contains("cargo build compiles the crate."));
    assert!(prompt.contains(&format!("2. {}: missed", criteria[1])));
    assert!(
        h.app
            .status_message
            .as_deref()
            .unwrap()
            .contains("Review prompt saved")
    );

    h.app.close_exercise_review();
    assert_eq!(h.app.screen, Screen::TrackView);
    assert!(
        !h.app.profile.is_completed("rust", "rust.p0.setup"),
        "practice only"
    );
}

#[test]
fn a_on_a_kata_lists_the_files_to_attach() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    pass_lesson(&mut h.app, "rust.p0.setup");
    select(&mut h.app, "rust.p0.hello-dojo");

    h.app.ai_review_prompt();
    assert!(
        h.app
            .status_message
            .as_deref()
            .unwrap()
            .contains("Start the kata first")
    );

    h.app.activate_selected();
    h.app.ai_review_prompt();

    let status = h.app.status_message.clone().unwrap();
    assert!(status.contains("Attach: src/lib.rs"), "{status}");
    let prompt = std::fs::read_to_string(
        h.workspace
            .path()
            .join(".dojo/prompts/rust.p0.hello-dojo.md"),
    )
    .unwrap();
    assert!(prompt.contains("src/lib.rs"));
}

#[test]
fn b_opens_a_language_list_and_enter_switches_the_bridge() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p1.ownership-basics");

    h.app.open_bridge_picker();
    assert_eq!(h.app.screen, Screen::BridgePicker);
    let screen = screen_text(&h.app);
    for name in ["Java", "Python", "JavaScript / TypeScript", "C#", "Go"] {
        assert!(screen.contains(name), "{name} is listed");
    }

    let languages = h.app.bridge_languages();
    h.app.bridge_cursor = languages.iter().position(|key| key == "python").unwrap();
    h.app.choose_bridge_language();

    assert_eq!(h.app.screen, Screen::TrackView);
    assert_eq!(h.app.profile.settings.bridge_from, "python");
    assert!(screen_text(&h.app).contains("Bridge: Python"));

    h.app.open_bridge_picker();
    h.app.bridge_picker_down();
    h.app.close_bridge_picker();
    assert_eq!(
        h.app.profile.settings.bridge_from, "python",
        "Esc changes nothing"
    );
}

#[test]
fn slash_finds_a_topic_in_any_track_and_opens_a_locked_lesson_as_practice() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p0.setup");

    h.app.open_topic_study();
    assert_eq!(h.app.screen, Screen::TopicStudy);
    "systemd".chars().for_each(|c| h.app.topic_type(c));
    // Role tracks such as DevOps teach the same skill, so pick the Linux track's topic.
    let study = h.app.topic_study.as_mut().unwrap();
    let linux = study
        .matches()
        .iter()
        .position(|topic| topic.track_id == "linux")
        .expect("the Linux track teaches systemd");
    assert_eq!(study.matches()[linux].skill_id, "linux.systemd-services");
    study.cursor = linux;

    h.app.topic_enter();
    assert!(screen_text(&h.app).contains("study only"));
    h.app.topic_enter();

    assert_eq!(h.app.screen, Screen::TrackView);
    assert_eq!(h.app.active_track().id, "linux");
    assert_eq!(selected_ids(&h.app).1, "linux.p2.systemd-services");
    assert!(
        h.app
            .status_message
            .as_deref()
            .unwrap()
            .contains("Study mode")
    );

    h.app.start_lesson_quiz();
    let session = h
        .app
        .quiz
        .as_ref()
        .expect("a practice quiz opens in a locked phase");
    assert!(session.practice);
    take_quiz(&mut h.app, 0);
    assert!(
        h.app
            .status_message
            .as_deref()
            .unwrap()
            .contains("Nothing was recorded")
    );
    assert!(
        !h.app
            .profile
            .is_completed("linux", "linux.p2.systemd-services")
    );
}

#[test]
fn a_topic_practice_quiz_mixes_its_lessons_and_records_nothing() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    h.app.open_topic_study();
    "permissions".chars().for_each(|c| h.app.topic_type(c));
    h.app.topic_enter();
    h.app.start_topic_quiz();

    assert_eq!(h.app.screen, Screen::Quiz);
    assert!(h.app.quiz.as_ref().unwrap().title.starts_with("Practice:"));
    take_quiz(&mut h.app, 1);
    assert!(
        h.app
            .status_message
            .as_deref()
            .unwrap()
            .starts_with("🎯 Practice")
    );
    let linux = h.app.catalog.track("linux").unwrap();
    assert_eq!(h.app.profile.track_xp(linux), 0);
}

#[test]
fn a_mock_interview_asks_reveals_rates_and_suggests_what_to_study() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p0.setup");

    h.app.open_interview();
    assert_eq!(h.app.screen, Screen::Interview);
    assert!(screen_text(&h.app).contains("Which level"));
    h.app.interview_down(); // Senior
    h.app.interview_enter();
    let total = h.app.interview.as_ref().unwrap().questions.len();
    assert!(total >= 3);
    assert!(
        h.app
            .interview
            .as_ref()
            .unwrap()
            .questions
            .iter()
            .all(|q| q.level == dojo_core::InterviewLevel::Senior)
    );

    for index in 0..total {
        assert!(!screen_text(&h.app).contains("A strong answer covers"));
        h.app.interview_enter();
        assert!(screen_text(&h.app).contains("A strong answer covers"));
        h.app.interview_rate(if index == 0 {
            crate::interview_sim::Rating::Missed
        } else {
            crate::interview_sim::Rating::Covered
        });
    }
    let summary = screen_text(&h.app);
    assert!(summary.contains("Interview finished"));
    assert!(summary.contains("Study next"));

    h.app.interview_prompt();
    let prompt =
        std::fs::read_to_string(h.workspace.path().join(".dojo/prompts/interview-rust.md"))
            .unwrap();
    assert!(prompt.contains("A strong answer covers"));
    h.app.interview_enter();
    assert_eq!(h.app.screen, Screen::TrackView);
}

#[test]
fn written_interview_answers_become_an_evaluation_prompt() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p0.setup");
    h.app.open_interview();
    h.app.interview_enter(); // Mid-level

    let file = h
        .app
        .interview
        .as_ref()
        .unwrap()
        .answers_file
        .clone()
        .expect("answers file");
    let template = std::fs::read_to_string(&file).unwrap();
    assert!(template.contains("## Question 1"));

    h.app.interview_evaluation_prompt();
    assert!(
        h.app
            .status_message
            .as_deref()
            .unwrap()
            .contains("Write your answers first")
    );

    let answered = template.replacen(
        "<!-- Answer 1 below this line -->",
        "<!-- Answer 1 below this line -->\nA trait object uses a vtable for dynamic dispatch.",
        1,
    );
    std::fs::write(&file, answered).unwrap();
    h.app.interview_enter();
    h.app.interview_rate(crate::interview_sim::Rating::Partly);
    h.app.interview_evaluation_prompt();

    let prompt = std::fs::read_to_string(
        h.workspace
            .path()
            .join(".dojo/prompts/interview-evaluation-rust.md"),
    )
    .unwrap();
    assert!(prompt.contains("A trait object uses a vtable for dynamic dispatch."));
    assert!(prompt.contains("I think I covered it partly"));
    assert!(prompt.contains("(no written answer)"));
    assert!(prompt.contains("Key points of a strong answer"));
}

// ---- katas in several languages (D079) ---------------------------------------

const DAILY_REPORT: &str = "design-patterns.p0.daily-report";

fn ready_daily_report(app: &mut App) {
    pass_lesson(app, "design-patterns.p0.why-patterns");
    pass_lesson(app, "design-patterns.p0.solid");
    select(app, DAILY_REPORT);
}

#[test]
fn a_kata_in_several_languages_follows_the_bridge_language() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    h.app.profile.settings.bridge_from = "python".into();
    select(&mut h.app, DAILY_REPORT);

    let screen = screen_text(&h.app);
    assert!(screen.contains("Kata language: Python"), "{screen}");
    assert!(screen.contains("[L]"), "{screen}");

    h.app.activate_selected();
    let dir = h
        .workspace
        .path()
        .join("design-patterns/p0/daily-report.python");
    assert!(
        dir.join("README.md").is_file(),
        "the Python statement is copied"
    );
    assert!(
        dir.join("daily_report.py").is_file(),
        "the Python starter is copied"
    );
    assert!(
        !h.workspace
            .path()
            .join("design-patterns/p0/daily-report")
            .exists(),
        "the Java folder is not created"
    );
}

#[test]
fn the_primary_language_keeps_the_plain_kata_folder() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    h.app.profile.settings.bridge_from = "java".into();
    select(&mut h.app, DAILY_REPORT);

    h.app.activate_selected();

    let dir = h.workspace.path().join("design-patterns/p0/daily-report");
    assert!(dir.join("pom.xml").is_file(), "{}", dir.display());
}

#[test]
fn l_switches_the_kata_language_of_the_track_and_remembers_it() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    h.app.profile.settings.bridge_from = "java".into();
    select(&mut h.app, DAILY_REPORT);

    h.app.switch_kata_language();

    assert_eq!(
        h.app.profile.settings.kata_languages.get("design-patterns"),
        Some(&"python".to_string())
    );
    let status = h.app.status_message.clone().unwrap();
    assert!(status.contains("Python"), "{status}");
    assert!(status.contains("C#") && status.contains("Go"), "{status}");
    assert!(screen_text(&h.app).contains("Kata language: Python"));
    let stored = h.app.store.load_settings().unwrap().unwrap();
    assert_eq!(stored.kata_languages, h.app.profile.settings.kata_languages);

    // The choice beats the bridge language and goes round the list.
    h.app.profile.settings.bridge_from = "go".into();
    for _ in 0..4 {
        h.app.switch_kata_language();
    }
    assert_eq!(
        h.app.profile.settings.kata_languages.get("design-patterns"),
        Some(&"java".to_string())
    );
}

#[test]
fn l_on_a_kata_in_one_language_says_so() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p0.hello-dojo");

    h.app.switch_kata_language();

    assert!(h.app.profile.settings.kata_languages.is_empty());
    assert!(status(&h.app).contains("only in"), "{}", status(&h.app));
}

#[test]
fn passing_any_language_completes_the_node_once_with_its_xp() {
    let runner = FakeRunner::returning(&[CheckOutcome::Passed, CheckOutcome::Passed]);
    let mut h = harness(memory_store(), Mode::Learner, runner.clone());
    init_repo(h.workspace.path());
    h.app.profile.settings.bridge_from = "go".into();
    ready_daily_report(&mut h.app);

    h.app.activate_selected();
    run_check(&mut h.app);

    assert!(h.app.profile.is_completed("design-patterns", DAILY_REPORT));
    assert!(status(&h.app).contains("+200 XP"), "{}", status(&h.app));
    assert_eq!(
        git(h.workspace.path(), &["log", "-1", "--format=%s"]),
        "design-patterns/p0/daily-report.go: passed (2/2 tests passed)"
    );

    // Doing it again in another language is practice: no XP twice.
    h.app
        .profile
        .settings
        .kata_languages
        .insert("design-patterns".into(), "csharp".into());
    h.app.activate_selected();
    run_check(&mut h.app);
    assert!(!status(&h.app).contains("XP"), "{}", status(&h.app));
    assert_eq!(
        h.app.profile.earned_xp("design-patterns", DAILY_REPORT),
        200
    );
    assert_eq!(
        *runner.images.lock().unwrap(),
        vec!["dojo-go", "dojo-dotnet"]
    );
}

#[test]
fn saving_a_file_in_a_language_folder_checks_that_language() {
    let runner = FakeRunner::returning(&[CheckOutcome::TestsFailed]);
    let mut h = harness(memory_store(), Mode::Learner, runner.clone());
    let changed = h
        .workspace
        .path()
        .join("design-patterns/p0/daily-report.javascript/dailyReport.ts");

    h.app.on_workspace_change(&changed);

    assert!(h.app.is_checking("design-patterns", DAILY_REPORT));
    let finished = h.app.checks.wait().unwrap();
    assert!(
        finished
            .target
            .kata_dir
            .ends_with("daily-report.javascript")
    );
    assert_eq!(*runner.images.lock().unwrap(), vec!["dojo-node"]);
}

#[test]
fn hints_come_in_the_chosen_language() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    h.app.profile.settings.bridge_from = "go".into();
    ready_daily_report(&mut h.app);

    h.app.reveal_hint();

    let go_hint = h
        .app
        .active_track()
        .node(DAILY_REPORT)
        .and_then(|node| node.kata_variant("go"))
        .map(|kata| kata.hints[0].clone())
        .unwrap();
    let first_line = go_hint.lines().next().unwrap().to_string();
    let screen = screen_text(&h.app);
    assert!(
        screen.contains(&first_line[..40.min(first_line.len())]),
        "{screen}"
    );
}

fn sample_exam() -> dojo_core::Exam {
    let question = |n: usize| dojo_core::ExamQuestion {
        id: format!("q{n}"),
        domain: "Basics".into(),
        skill: "skill".into(),
        difficulty: 1,
        prompt: format!("Question number {n}?"),
        options: vec!["a".into(), "b".into(), "c".into(), "d".into()],
        answer: 0,
        explanation: "Because the first option is right.".into(),
    };
    dojo_core::Exam {
        id: "sample".into(),
        title: "Sample exam".into(),
        source: "https://example.com".into(),
        duration_minutes: 30,
        questions_per_exam: 5,
        pass_score: 700,
        tracks: vec![],
        domains: vec![dojo_core::ExamDomain {
            name: "Basics".into(),
            weight: 100.0,
        }],
        questions: (0..8).map(question).collect(),
    }
}

#[test]
fn the_mock_exam_scores_against_the_pass_mark_and_asks_before_leaving() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    h.app.catalog.exams.clear();
    h.app.open_exam();
    assert_ne!(h.app.screen, Screen::Exam, "no exams, no screen");

    h.app.catalog.exams.push(sample_exam());
    h.app.open_exam();
    assert_eq!(h.app.screen, Screen::Exam);
    h.app.exam_enter();
    for _ in 0..4 {
        h.app.exam_answer(0);
        h.app.exam_step(1);
    }
    assert!(screen_text(&h.app).contains("Question 5/5"));

    h.app.exam_escape();
    assert_eq!(h.app.screen, Screen::Exam, "Esc asks before abandoning");
    h.app.exam_answer(1);
    h.app.exam_finish();
    assert!(
        h.app.exam.as_ref().unwrap().result.is_none(),
        "F asks first"
    );
    h.app.exam_finish();
    let result = h.app.exam.as_ref().unwrap().result.clone().unwrap();
    assert_eq!(
        (result.correct, result.score, result.passed),
        (4, 800, true)
    );
    assert!(screen_text(&h.app).contains("PASSED"));

    h.app.exam_escape();
    assert_eq!(h.app.screen, Screen::TrackView);
}

// ---- navigation of D090 -------------------------------------------------------

/// Moves the cursor down until it rests on `wanted`.
fn move_to(app: &mut App, wanted: crate::tree::TreeRow) {
    for _ in 0..200 {
        if app.tree.current() == Some(wanted) {
            return;
        }
        app.move_down();
    }
    panic!("{wanted:?} not reached");
}

#[test]
fn the_tree_opens_only_the_current_phase_and_phases_open_and_close() {
    use crate::tree::TreeRow;
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p0.setup");
    h.app.selector_cursor = h.app.catalog.track_index("rust").unwrap();
    h.app.confirm_selection();

    assert_eq!(
        selected_ids(&h.app).1,
        "rust.p0.setup",
        "first node not done"
    );
    assert!(h.app.tree.is_phase_open(0));
    assert!(!h.app.tree.is_phase_open(1));

    move_to(&mut h.app, TreeRow::Phase { phase: 1 });
    let screen = screen_text(&h.app);
    assert!(screen.contains("[Enter/→] Open phase"), "{screen}");
    h.app.enter_selected();
    assert!(h.app.tree.is_phase_open(1));
    h.app.move_down();
    assert!(h.app.tree.selected(h.app.active_track()).is_some());
    h.app.collapse_selected();
    assert_eq!(h.app.tree.current(), Some(TreeRow::Phase { phase: 1 }));
    assert!(!h.app.tree.is_phase_open(1));
}

#[test]
fn a_sidequest_of_another_track_shows_in_every_track_it_asks_for() {
    use crate::tree::{Section, TreeRow};
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    h.app.selector_cursor = h.app.catalog.track_index("python").unwrap();
    h.app.confirm_selection();

    move_to(&mut h.app, TreeRow::Section(Section::Sidequests));
    h.app.enter_selected();
    let foreign = h
        .app
        .track_sidequests()
        .iter()
        .position(|quest| quest.track_id != "python")
        .expect("a sidequest of another track asks for Python");
    move_to(
        &mut h.app,
        TreeRow::Item {
            section: Section::Sidequests,
            index: foreign,
        },
    );
    let quest = h.app.tree_sidequest().unwrap().clone();
    let screen = screen_text(&h.app);
    assert!(screen.contains("↗"), "{screen}");
    assert!(screen.contains(&quest.title), "{screen}");

    h.app.enter_selected();
    assert!(
        status(&h.app).contains("Missing") || status(&h.app).contains("🔒"),
        "{}",
        status(&h.app)
    );
}

#[test]
fn a_track_lists_its_related_exams_and_enter_opens_one() {
    use crate::tree::{Section, TreeRow};
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    h.app.selector_cursor = h.app.catalog.track_index("kubernetes").unwrap();
    h.app.confirm_selection();
    assert_eq!(h.app.exams_for("kubernetes").len(), 1);

    move_to(&mut h.app, TreeRow::Section(Section::Exams));
    h.app.enter_selected();
    h.app.move_down();
    assert_eq!(h.app.tree_exam().unwrap().id, "kcna");
    h.app.enter_selected();

    assert_eq!(h.app.screen, Screen::Exam);
    let kcna = h
        .app
        .catalog
        .exams
        .iter()
        .position(|exam| exam.id == "kcna");
    match h.app.exam.as_ref().unwrap().stage {
        crate::exam_sim::ExamStage::Picking { cursor } => assert_eq!(Some(cursor), kcna),
        _ => panic!("the exam list should be open"),
    }
}

#[test]
fn a_theme_chosen_in_settings_is_saved_and_repaints_the_screen() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    h.app.open_tab(crate::settings_actions::Tab::Settings);
    assert_eq!(h.app.screen, Screen::Settings);
    let sakura = crate::theme::THEMES
        .iter()
        .position(|theme| theme.id == "sakura")
        .unwrap();
    while h.app.settings_cursor != sakura {
        h.app.settings_down();
    }
    h.app.settings_enter();

    assert_eq!(h.app.profile.settings.theme, "sakura");
    assert_eq!(
        h.app.store.load_settings().unwrap().unwrap().theme,
        "sakura"
    );
    let mut terminal = Terminal::new(TestBackend::new(160, 40)).unwrap();
    terminal.draw(|frame| render(frame, &h.app)).unwrap();
    let unpainted: Vec<_> = terminal
        .backend()
        .buffer()
        .content()
        .iter()
        .filter(|cell| !matches!(cell.bg, ratatui::style::Color::Rgb(..)))
        .map(|cell| cell.bg)
        .collect();
    // The test backend leaves the second half of each emoji blank; the terminal does not.
    assert!(
        unpainted.len() < 40,
        "every drawn cell gets the theme's background: {unpainted:?}"
    );
}

#[test]
fn question_mark_lists_every_key_and_the_footer_follows_the_row() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    select(&mut h.app, "rust.p0.hello-dojo");
    h.app.status_message = None;
    let screen = screen_text(&h.app);
    assert!(screen.contains("[C] Check"), "{screen}");
    assert!(!screen.contains("[G] Career"), "{screen}");

    h.app.open_help();
    let screen = screen_text(&h.app);
    assert!(screen.contains("All keys"), "{screen}");
    assert!(screen.contains("placement test"), "{screen}");
}

#[test]
fn tab_in_the_track_selector_keeps_only_started_tracks() {
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    h.app.open_selector();
    let all: usize = h
        .app
        .selector_groups()
        .iter()
        .map(|(_, tracks)| tracks.len())
        .sum();
    assert_eq!(all, h.app.catalog.tracks.len());

    h.app.toggle_selector_filter();
    let started: Vec<usize> = h
        .app
        .selector_groups()
        .into_iter()
        .flat_map(|(_, tracks)| tracks)
        .collect();
    assert_eq!(
        started,
        vec![h.app.active_track_index()],
        "only the active track"
    );
}

#[test]
fn the_versions_section_lists_the_releases_of_a_language_track() {
    use crate::tree::{Section, TreeRow};
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    h.app.selector_cursor = h.app.catalog.track_index("nodejs").unwrap();
    h.app.confirm_selection();

    move_to(&mut h.app, TreeRow::Section(Section::Versions));
    h.app.enter_selected();
    let phases = h.app.active_track().phases.len();
    move_to(&mut h.app, TreeRow::Phase { phase: phases + 1 });
    let screen = screen_text(&h.app);

    assert!(screen.contains("Versions"), "{screen}");
    assert!(screen.contains("Node.js 22"), "{screen}");
    assert!(screen.contains("LTS · until 2028-04"), "{screen}");
    assert!(screen.contains("[Enter/→] Open version"), "{screen}");
    assert!(
        screen.contains("What Node.js 24 Added over 22"),
        "the version's nodes: {screen}"
    );
    assert!(
        screen.contains("Node.js › Node.js 24"),
        "breadcrumb: {screen}"
    );
    if std::env::var_os("DOJO_PRINT_SCREEN").is_some() {
        for line in screen.chars().collect::<Vec<_>>().chunks(160) {
            println!("{}", line.iter().collect::<String>());
        }
    }
}

#[test]
fn u_writes_the_publish_kit_of_a_finished_portfolio_sidequest() {
    const KV: &str = "rust.sidequest.kv-server";
    let mut h = harness(memory_store(), Mode::Learner, FakeRunner::returning(&[]));
    let calculator = h.app.catalog.sidequest(CALCULATOR).unwrap().clone();
    h.app.publish_sidequest(&calculator);
    assert!(
        status(&h.app).contains("not a portfolio sidequest"),
        "{}",
        status(&h.app)
    );

    let quest = h.app.catalog.sidequest(KV).unwrap().clone();
    assert!(quest.portfolio.is_some());
    h.app.publish_sidequest(&quest);
    assert!(
        status(&h.app).contains("Pass all 5 stages first"),
        "{}",
        status(&h.app)
    );

    for stage in &quest.stages {
        h.app
            .profile
            .apply(&dojo_core::ProgressEvent::SidequestStagePassed {
                track_id: "rust".into(),
                stage_id: stage.id.clone(),
                xp: 30,
                on: App::today(),
            });
    }
    let solution = h.workspace.path().join("rust/sidequests/kv-server");
    std::fs::create_dir_all(solution.join("src")).unwrap();
    std::fs::write(solution.join("src/main.rs"), "fn main() {}").unwrap();
    let xp = h.app.profile.sidequest_xp;

    h.app.publish_sidequest(&quest);
    assert!(
        status(&h.app).contains("Publish kit written"),
        "{}",
        status(&h.app)
    );
    let kit = h.workspace.path().join("portfolio/kv-server");
    assert!(kit.join("src/main.rs").is_file());
    assert!(kit.join("PUBLISH.md").is_file());
    assert!(kit.join(".github/workflows/ci.yml").is_file());
    assert!(
        std::fs::read_to_string(kit.join("README.md"))
            .unwrap()
            .contains("crash-safe key-value server")
    );
    assert!(kit.join(".dojo-checks/dojo-rust").is_dir());
    assert_eq!(h.app.profile.sidequest_xp, xp, "publishing gives nothing");

    h.app.publish_sidequest(&quest);
    assert!(status(&h.app).contains("already"), "{}", status(&h.app));
}

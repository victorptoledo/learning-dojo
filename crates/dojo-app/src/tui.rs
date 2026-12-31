use crate::app::{App, Screen, Services};
use crate::code_workspace;
use crate::editor::Editor;
use crate::environment::Environment;
use crate::settings_actions::Tab;
use crate::setup::SetupJob;
use crate::ui;
use crate::watcher::WorkspaceWatcher;
use crate::workspace::Workspace;
use anyhow::{Result, anyhow};
use crossterm::event::{self, Event, KeyCode, KeyEvent, KeyEventKind, KeyModifiers};
use dojo_content::Severity;
use dojo_core::Mode;
use dojo_runner::DockerRunner;
use dojo_store::{ImportOutcome, SqliteStore, import_v1_profile};
use ratatui::DefaultTerminal;
use std::fs;
use std::path::PathBuf;
use std::sync::Arc;
use std::time::{Duration, Instant};

const POLL_INTERVAL: Duration = Duration::from_millis(100);
/// Longest wait for a running check to stop when the app closes.
const CLOSE_LIMIT: Duration = Duration::from_secs(35);
/// How often what a killed dojo left in Docker is looked for.
const SWEEP_INTERVAL: Duration = Duration::from_secs(120);
/// How often an idle screen is drawn again (the date or a retry pause may have moved on).
const IDLE_REDRAW: Duration = Duration::from_secs(1);

pub struct Options {
    pub content_dir: PathBuf,
    pub db_path: PathBuf,
    pub v1_profile: PathBuf,
    pub workspace: PathBuf,
    pub editor: String,
    pub dev: bool,
}

pub fn run(options: &Options) -> Result<()> {
    let loaded = dojo_content::load(&options.content_dir)?;
    let mut store = SqliteStore::open(&options.db_path).map_err(|error| anyhow!(error))?;
    let import = import_v1_profile(
        &options.v1_profile,
        &loaded.catalog,
        &mut store,
        App::today(),
    )?;
    let mode = if options.dev {
        Mode::Dev
    } else {
        Mode::Learner
    };
    fs::create_dir_all(&options.workspace)?;
    let mut code_workspace = code_workspace::for_dojo(&options.content_dir, &options.workspace)?;
    code_workspace.name_folders(&loaded.catalog);
    let mut editor = Editor::new(&options.editor);
    let mut code_workspace_for_app = None;
    if editor.is_vscode_like() {
        editor = editor.with_project(code_workspace.write()?);
        code_workspace_for_app = Some(code_workspace);
    }
    let runner = Arc::new(DockerRunner::default());
    let services = Services {
        store: Box::new(store),
        runner: runner.clone(),
        workspace: Workspace::new(&options.workspace),
        environment: Some(Environment::new(
            editor.clone(),
            &std::path::absolute("runner-images")?,
        )),
        editor,
        code_workspace: code_workspace_for_app,
        clipboard: Some(crate::clipboard::copy),
    };
    let repository = Workspace::new(&options.workspace).ensure_repository();
    let mut app = App::new(loaded.catalog, services, mode)?;
    app.status_message =
        startup_message(loaded.report.count(Severity::Error), &import).or_else(|| {
            let reason = repository.err()?;
            Some(format!(
                "⚠ Your solutions will not be committed: {} is not a git repository ({reason}).",
                options.workspace.display()
            ))
        });
    let mut watcher = WorkspaceWatcher::start(&options.workspace)
        .map_err(|error| anyhow!("cannot watch {}: {error}", options.workspace.display()))?;

    let sweeper = Arc::clone(&runner);
    // Checks of a dojo that was killed. Docker may be closed, so a failure is not news.
    std::thread::spawn(move || {
        loop {
            let _ = sweeper.remove_leftovers();
            std::thread::sleep(SWEEP_INTERVAL);
        }
    });

    let mut terminal = ratatui::init();
    let result = event_loop(&mut terminal, &mut app, &mut watcher);
    ratatui::restore();
    if app.checks.running().is_some() {
        println!("Stopping the running check…");
        runner.cancel();
        if !app.checks.close(CLOSE_LIMIT) {
            println!(
                "Docker is slow to answer: what is left of the check goes away the next time the dojo opens."
            );
        }
    }
    result?;
    println!("🥋 Good training at the Learning Dojo. See you on the mat!");
    Ok(())
}

fn startup_message(content_errors: usize, import: &ImportOutcome) -> Option<String> {
    if content_errors > 0 {
        return Some(format!(
            "⚠ Content has {content_errors} errors — run `dojo content validate`."
        ));
    }
    match import {
        ImportOutcome::NothingToImport => None,
        ImportOutcome::Imported {
            completed_nodes,
            unknown_nodes,
            backup,
        } => Some(format!(
            "Imported {completed_nodes} completed nodes from the v1 profile ({unknown_nodes} no longer exist); old file kept as {}.",
            backup.display()
        )),
    }
}

fn event_loop(
    terminal: &mut DefaultTerminal,
    app: &mut App,
    watcher: &mut WorkspaceWatcher,
) -> Result<()> {
    // The screen is drawn when something may have changed: a key, a resize, a save, or
    // background work (a check, a setup job, the exam clock). An idle dojo only refreshes
    // now and then, instead of rebuilding every frame ten times a second.
    let mut redraw = true;
    let mut drawn_at = Instant::now();
    loop {
        let busy = app.has_background_work();
        app.poll_checks();
        app.poll_setup();
        app.poll_exam();
        for changed in watcher.settled_changes() {
            app.on_workspace_change(&changed);
            redraw = true;
        }
        if redraw || busy || drawn_at.elapsed() >= IDLE_REDRAW {
            terminal.draw(|frame| ui::render(frame, app))?;
            redraw = false;
            drawn_at = Instant::now();
        }
        if !event::poll(POLL_INTERVAL)? {
            continue;
        }
        redraw = true;
        if let Event::Key(key) = event::read()?
            && key.kind == KeyEventKind::Press
            && handle_key(app, key) == Flow::Quit
        {
            return Ok(());
        }
    }
}

#[derive(PartialEq, Eq)]
enum Flow {
    Continue,
    Quit,
}

/// No key of the dojo uses Ctrl, so Ctrl+C must not act as `c`. AltGr arrives as Ctrl+Alt
/// on Windows and types real characters.
fn is_ctrl_combination(key: KeyEvent) -> bool {
    key.modifiers.contains(KeyModifiers::CONTROL) && !key.modifiers.contains(KeyModifiers::ALT)
}

fn handle_key(app: &mut App, key: KeyEvent) -> Flow {
    if is_ctrl_combination(key) {
        return Flow::Continue;
    }
    match app.screen {
        Screen::TrackSelector => handle_selector_key(app, key.code),
        Screen::Quiz => handle_quiz_key(app, key.code),
        Screen::Setup => handle_setup_key(app, key.code),
        Screen::Placement => handle_placement_key(app, key.code),
        Screen::Career => handle_career_key(app, key.code),
        Screen::BridgePicker => handle_bridge_key(app, key.code),
        Screen::TopicStudy => handle_topic_key(app, key.code),
        Screen::Interview => handle_interview_key(app, key.code),
        Screen::ExerciseReview => handle_exercise_review_key(app, key.code),
        Screen::Exam => handle_exam_key(app, key.code),
        Screen::Sidequests => handle_sidequest_key(app, key.code),
        Screen::Help => {
            if matches!(key.code, KeyCode::Esc | KeyCode::Char('?' | 'q')) {
                app.close_help();
            }
        }
        Screen::Settings => handle_settings_key(app, key.code),
        Screen::Reviews => handle_reviews_key(app, key.code),
        Screen::TrackView => return handle_track_key(app, key.code),
    }
    Flow::Continue
}

fn handle_placement_key(app: &mut App, code: KeyCode) {
    let typing = matches!(
        app.placement_question_kind(),
        Some(dojo_core::QuestionKind::Text { .. })
    );
    match code {
        KeyCode::Esc => app.cancel_placement(),
        KeyCode::Enter => app.placement_confirm(),
        KeyCode::Backspace => app.placement_backspace(),
        KeyCode::Char(character) if typing => app.placement_type(character),
        KeyCode::Char(digit @ '0'..='9') => app.placement_choose(digit as usize - '0' as usize),
        _ => {}
    }
}

fn handle_career_key(app: &mut App, code: KeyCode) {
    match code {
        KeyCode::Esc | KeyCode::Char('g' | 'G' | 'q') => app.close_careers(),
        KeyCode::Down | KeyCode::Char('j') => app.career_down(),
        KeyCode::Up | KeyCode::Char('k') => app.career_up(),
        KeyCode::Enter | KeyCode::Char(' ') => app.toggle_target_career(),
        _ => {}
    }
}

fn handle_sidequest_key(app: &mut App, code: KeyCode) {
    match code {
        KeyCode::Esc | KeyCode::Char('s' | 'S' | 'q') => app.close_sidequests(),
        KeyCode::Down | KeyCode::Char('j') => app.sidequest_down(),
        KeyCode::Up | KeyCode::Char('k') => app.sidequest_up(),
        KeyCode::Enter => app.start_sidequest(),
        KeyCode::Char('c' | 'C') => app.check_selected_sidequest(),
        KeyCode::Char('a' | 'A') => app.review_selected_sidequest(),
        KeyCode::Char('u' | 'U') => app.publish_selected_sidequest(),
        KeyCode::PageDown => app.scroll_detail_down(),
        KeyCode::PageUp => app.scroll_detail_up(),
        _ => {}
    }
}

fn handle_interview_key(app: &mut App, code: KeyCode) {
    use crate::interview_sim::Rating;
    match code {
        KeyCode::Esc => app.close_interview(),
        KeyCode::Up | KeyCode::Char('k') => app.interview_up(),
        KeyCode::Down | KeyCode::Char('j') => app.interview_down(),
        KeyCode::Enter | KeyCode::Char(' ') => app.interview_enter(),
        KeyCode::Char('1') => app.interview_rate(Rating::Covered),
        KeyCode::Char('2') => app.interview_rate(Rating::Partly),
        KeyCode::Char('3') => app.interview_rate(Rating::Missed),
        KeyCode::Char('p' | 'P') => app.interview_prompt(),
        KeyCode::Char('e' | 'E') => app.interview_evaluation_prompt(),
        KeyCode::Char('w' | 'W') => app.open_interview_answers(),
        _ => {}
    }
}

fn handle_exercise_review_key(app: &mut App, code: KeyCode) {
    use crate::interview_sim::Rating;
    match code {
        KeyCode::Esc | KeyCode::Enter | KeyCode::Char('q') => app.close_exercise_review(),
        KeyCode::Char('1') => app.exercise_review_rate(Rating::Covered),
        KeyCode::Char('2') => app.exercise_review_rate(Rating::Partly),
        KeyCode::Char('3') => app.exercise_review_rate(Rating::Missed),
        KeyCode::Backspace => app.exercise_review_undo(),
        KeyCode::Char('w' | 'W') => app.exercise_review_open_answer(),
        KeyCode::Char('p' | 'P') => app.exercise_review_prompt(),
        _ => {}
    }
}

fn handle_exam_key(app: &mut App, code: KeyCode) {
    match code {
        KeyCode::Esc => app.exam_escape(),
        KeyCode::Up | KeyCode::Char('k') => app.exam_up(),
        KeyCode::Down | KeyCode::Char('j') => app.exam_down(),
        KeyCode::Enter => app.exam_enter(),
        KeyCode::Right | KeyCode::Char('n' | 'N') => app.exam_step(1),
        KeyCode::Left | KeyCode::Char('p' | 'P') => app.exam_step(-1),
        KeyCode::Char(c @ '1'..='4') => app.exam_answer(c as usize - '1' as usize),
        KeyCode::Char(c @ 'a'..='d') => app.exam_answer(c as usize - 'a' as usize),
        KeyCode::Char('f' | 'F') => app.exam_finish(),
        _ => {}
    }
}

fn handle_topic_key(app: &mut App, code: KeyCode) {
    let searching = app
        .topic_study
        .as_ref()
        .is_some_and(|study| study.open.is_none());
    match code {
        KeyCode::Esc => app.topic_back(),
        KeyCode::Down => app.topic_down(),
        KeyCode::Up => app.topic_up(),
        KeyCode::Enter => app.topic_enter(),
        KeyCode::Backspace => app.topic_backspace(),
        KeyCode::Char(character) if searching => app.topic_type(character),
        KeyCode::Char('q' | 'Q') => app.start_topic_quiz(),
        KeyCode::Char('i' | 'I') => app.start_topic_interview(),
        KeyCode::Char('j') => app.topic_down(),
        KeyCode::Char('k') => app.topic_up(),
        _ => {}
    }
}

fn handle_bridge_key(app: &mut App, code: KeyCode) {
    match code {
        KeyCode::Esc | KeyCode::Char('b' | 'B' | 'q') => app.close_bridge_picker(),
        KeyCode::Down | KeyCode::Char('j') => app.bridge_picker_down(),
        KeyCode::Up | KeyCode::Char('k') => app.bridge_picker_up(),
        KeyCode::Enter | KeyCode::Char(' ') => app.choose_bridge_language(),
        _ => {}
    }
}

fn handle_setup_key(app: &mut App, code: KeyCode) {
    match code {
        KeyCode::Esc => app.close_setup(),
        KeyCode::Enter => app.setup_continue(),
        KeyCode::Char('i' | 'I') => app.setup_run(SetupJob::Install),
        KeyCode::Char('u' | 'U') => app.setup_run(SetupJob::Update),
        KeyCode::Char('r' | 'R') => app.setup_run(SetupJob::Check),
        _ => {}
    }
}

fn handle_quiz_key(app: &mut App, code: KeyCode) {
    let finished = app
        .quiz
        .as_ref()
        .is_some_and(|session| session.score().is_some());
    if finished {
        if matches!(code, KeyCode::Enter | KeyCode::Esc) {
            app.close_finished_quiz();
        }
        return;
    }
    let Some(session) = app.quiz.as_mut() else {
        return;
    };
    match code {
        KeyCode::Esc => app.abandon_quiz(),
        KeyCode::Enter => session.confirm(),
        KeyCode::Backspace => session.backspace(),
        KeyCode::Char(character) if session.is_text_question() => session.type_char(character),
        KeyCode::Char(digit @ '1'..='9') => session.choose(digit as usize - '0' as usize),
        _ => {}
    }
}

fn handle_settings_key(app: &mut App, code: KeyCode) {
    match code {
        KeyCode::Esc | KeyCode::Char(',' | 'q') => app.close_settings(),
        KeyCode::Down | KeyCode::Char('j') => app.settings_down(),
        KeyCode::Up | KeyCode::Char('k') => app.settings_up(),
        KeyCode::Enter | KeyCode::Char(' ') => app.settings_enter(),
        _ => {}
    }
}

fn handle_reviews_key(app: &mut App, code: KeyCode) {
    match code {
        KeyCode::Esc | KeyCode::Char('q') => app.close_reviews(),
        KeyCode::Down | KeyCode::Char('j') => app.reviews_down(),
        KeyCode::Up | KeyCode::Char('k') => app.reviews_up(),
        KeyCode::Enter => app.reviews_enter(),
        _ => {}
    }
}

fn handle_selector_key(app: &mut App, code: KeyCode) {
    match code {
        KeyCode::Esc | KeyCode::Char('q' | 'm' | 'M' | 't' | 'T') => app.close_selector(),
        KeyCode::Down | KeyCode::Char('j') => app.selector_down(),
        KeyCode::Up | KeyCode::Char('k') => app.selector_up(),
        KeyCode::Enter | KeyCode::Char(' ') => app.confirm_selection(),
        KeyCode::Tab => app.toggle_selector_filter(),
        _ => {}
    }
}

fn handle_track_key(app: &mut App, code: KeyCode) -> Flow {
    match code {
        KeyCode::Esc => return Flow::Quit,
        KeyCode::Char('m' | 'M' | 't' | 'T') => app.open_selector(),
        KeyCode::Down | KeyCode::Char('j') => app.move_down(),
        KeyCode::Up | KeyCode::Char('k') => app.move_up(),
        KeyCode::Right => app.expand_selected(),
        KeyCode::Left => app.collapse_selected(),
        KeyCode::Enter => app.enter_selected(),
        KeyCode::Char(' ') => app.toggle_selected(),
        KeyCode::Char('c' | 'C') => app.check_current(),
        KeyCode::Char('q' | 'Q') => app.start_lesson_quiz(),
        KeyCode::Char('o' | 'O') => app.open_selected(),
        KeyCode::Char('b' | 'B') => app.open_bridge_picker(),
        KeyCode::Char('l' | 'L') => app.switch_kata_language(),
        KeyCode::Char('/') => app.open_topic_study(),
        KeyCode::Char('i' | 'I') => app.open_interview(),
        KeyCode::Char('x' | 'X') => app.open_exam(),
        KeyCode::Char('p' | 'P') => app.start_placement(),
        KeyCode::Char('h' | 'H') => app.reveal_hint(),
        KeyCode::Char('f' | 'F') => app.start_practice(),
        KeyCode::Char('s' | 'S') => app.open_sidequests(),
        KeyCode::Char('r' | 'R') => app.start_review(),
        KeyCode::Char('g' | 'G') => app.open_careers(),
        KeyCode::Char('a' | 'A') => app.ai_review_prompt(),
        KeyCode::Char('u' | 'U') => app.publish_tree_sidequest(),
        KeyCode::Char('?') => app.open_help(),
        KeyCode::Char(',') => app.open_tab(Tab::Settings),
        KeyCode::Char('1') => app.open_tab(Tab::Track),
        KeyCode::Char('2') => app.open_tab(Tab::Review),
        KeyCode::Char('3') => app.open_tab(Tab::Exams),
        KeyCode::Char('4') => app.open_tab(Tab::Career),
        KeyCode::Char('5') => app.open_tab(Tab::Search),
        KeyCode::PageDown => app.scroll_detail_down(),
        KeyCode::PageUp => app.scroll_detail_up(),
        _ => {}
    }
    Flow::Continue
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn ctrl_c_is_not_the_letter_c_but_alt_gr_still_types() {
        let press = |modifiers| KeyEvent::new(KeyCode::Char('c'), modifiers);
        assert!(is_ctrl_combination(press(KeyModifiers::CONTROL)));
        assert!(!is_ctrl_combination(press(KeyModifiers::NONE)));
        assert!(!is_ctrl_combination(press(KeyModifiers::SHIFT)));
        let alt_gr = KeyModifiers::CONTROL | KeyModifiers::ALT;
        assert!(!is_ctrl_combination(press(alt_gr)));
    }
}

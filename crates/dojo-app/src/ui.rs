use crate::app::{App, Screen};
use crate::lesson_view::{quiz_status_line, render_lesson, render_quiz};
use crate::setup_view::render_setup;
use dojo_core::{
    CheckOutcome, CheckReport, Kata, KataLanguage, Mode, Node, NodeKind, Phase, Track,
};
use ratatui::{
    Frame,
    layout::{Constraint, Layout, Rect},
    style::{Color, Modifier, Style, Stylize},
    text::{Line, Span},
    widgets::{Block, Borders, Clear, List, ListItem, ListState, Paragraph, Wrap},
};

pub fn render(frame: &mut Frame, app: &App) {
    let [header, body, footer] = Layout::vertical([
        Constraint::Length(2),
        Constraint::Min(10),
        Constraint::Length(3),
    ])
    .areas(frame.area());
    crate::nav_view::render_top_bar(frame, app, header);
    render_body(frame, app, body);
    render_footer(frame, app, footer);
    match app.screen {
        Screen::TrackSelector => render_track_selector(frame, app, frame.area()),
        Screen::Quiz => render_quiz(frame, app, frame.area()),
        Screen::Setup => {
            if let Some(session) = &app.setup {
                render_setup(frame, session, frame.area());
            }
        }
        Screen::Placement => crate::placement_view::render_placement(frame, app, frame.area()),
        Screen::Career => crate::career_view::render_careers(frame, app, frame.area()),
        Screen::TopicStudy => crate::topic_study::render_topic_study(frame, app, frame.area()),
        Screen::Interview => crate::interview_sim::render_interview(frame, app, frame.area()),
        Screen::ExerciseReview => {
            crate::exercise_review::render_exercise_review(frame, app, frame.area());
        }
        Screen::Exam => crate::exam_sim::render_exam(frame, app, frame.area()),
        Screen::Sidequests => crate::sidequest_view::render_sidequests(frame, app, frame.area()),
        Screen::BridgePicker => {
            crate::bridge_picker::render_bridge_picker(frame, app, frame.area())
        }
        Screen::Help => crate::nav_view::render_help(frame, frame.area()),
        Screen::Settings => crate::nav_view::render_settings(frame, app, frame.area()),
        Screen::Reviews => crate::nav_view::render_reviews(frame, app, frame.area()),
        Screen::TrackView => {}
    }
    crate::theme::theme(&app.profile.settings.theme).paint(frame.buffer_mut());
}

// ---- body -------------------------------------------------------------------

fn render_body(frame: &mut Frame, app: &App, area: Rect) {
    let [tree_area, detail_area] =
        Layout::horizontal([Constraint::Percentage(42), Constraint::Percentage(58)]).areas(area);
    render_tree(frame, app, tree_area);
    render_detail(frame, app, detail_area);
}

fn render_tree(frame: &mut Frame, app: &App, area: Rect) {
    let track = app.active_track();
    let items = crate::nav_view::tree_items(app, area.width);
    let completed = app.profile.completed_count(track);
    let list = List::new(items)
        .block(titled(format!(
            " 🗺️ {} · {completed}/{} nodes ",
            track.name,
            track.node_count()
        )))
        .highlight_style(
            Style::default()
                .bg(Color::DarkGray)
                .add_modifier(Modifier::BOLD),
        )
        .highlight_symbol("▶");
    let mut state = ListState::default().with_selected(app.tree.cursor());
    frame.render_stateful_widget(list, area, &mut state);
}

fn render_detail(frame: &mut Frame, app: &App, area: Rect) {
    let track = app.active_track();
    let Some((phase, node)) = app.tree.selected(track) else {
        match app.tree.current() {
            Some(row) => crate::nav_view::render_row_detail(frame, app, row, area),
            None => frame.render_widget(
                Paragraph::new("This track has no nodes yet.").block(titled(" 📖 Node ")),
                area,
            ),
        }
        return;
    };
    // The lower panel holds the lesson document or the kata; the summary stays short.
    let summary_height = 25;
    let [summary_area, bridge_area] = Layout::vertical([
        Constraint::Percentage(summary_height),
        Constraint::Percentage(100 - summary_height),
    ])
    .areas(area);
    render_summary(frame, app, track, phase, node, summary_area);
    match app.chosen_kata(&track.id, node) {
        Some(kata) => render_kata(frame, app, track, phase, node, kata, bridge_area),
        None => render_lesson(frame, app, track, node, bridge_area),
    }
}

fn render_kata(
    frame: &mut Frame,
    app: &App,
    track: &Track,
    phase: &Phase,
    node: &Node,
    kata: &Kata,
    area: Rect,
) {
    let dir = app.workspace.variant_dir(track, phase, node, kata);
    let key = (track.id.clone(), node.id.clone());
    let mut lines = Vec::new();
    lines.extend(kata_language_line(node, kata));
    if node.kind == NodeKind::Checkpoint {
        if app.profile.belt_exam(&track.id) == Some(node.id.as_str()) {
            lines.push(Line::from(
                "🏆 Belt Exam: passing this checkpoint confirms the nodes you placed out (⏭) and gives their XP."
                    .bold()
                    .yellow(),
            ));
        }
        lines.push(Line::from(
            "📋 Checkpoint: pass the quiz [Q] and the integration kata below."
                .bold()
                .magenta(),
        ));
        lines.push(quiz_status_line(app, track, node));
        lines.push(Line::from(""));
    }
    lines.extend(kata_steps(
        &short_path(app, &dir),
        dir.exists(),
        kata.language(),
    ));
    lines.push(Line::from(""));
    lines.push(check_status_line(app, &key));
    if let Some(report) = app.last_reports.get(&key) {
        lines.extend(report_lines(report));
    }
    lines.extend(hint_lines(app, track, node, kata));
    lines.extend(practice_lines(app, node));
    lines.push(Line::from(""));
    lines.push(Line::from(
        "🤖 [A] copies a review prompt for an AI of your choice: attach your files and get a code review (feedback only)."
            .dark_gray(),
    ));
    lines.push(Line::from(""));
    lines.push(Line::from("📜 The challenge".bold().cyan()));
    lines.extend(
        kata.statement
            .lines()
            .map(|line| Line::from(line.to_string())),
    );
    let paragraph = Paragraph::new(lines)
        .wrap(Wrap { trim: false })
        .scroll((app.detail_scroll, 0))
        .block(titled(" 🥋 Kata · [PgUp/PgDn] scroll "));
    frame.render_widget(paragraph, area);
}

/// The hints opened so far and how to open the next one.
fn hint_lines(app: &App, track: &Track, node: &Node, kata: &Kata) -> Vec<Line<'static>> {
    if kata.hints.is_empty() {
        return Vec::new();
    }
    let opened = app.profile.hints_revealed(&track.id, &node.id);
    let done = app.profile.is_completed(&track.id, &node.id);
    let total = kata.hints.len();
    let next = crate::mentor_actions::hint_key_label(opened, total, done)
        .map_or(String::new(), |label| format!(" · {label}"));
    let mut lines = vec![
        Line::from(""),
        Line::from(
            format!("💡 Hints: {opened} of {total} open{next}")
                .bold()
                .yellow(),
        ),
    ];
    for (level, hint) in kata.hints.iter().take(usize::from(opened)).enumerate() {
        lines.push(Line::from(format!("Hint {}", level + 1).bold()));
        lines.extend(crate::lesson_view::markdown_lines(hint));
    }
    lines
}

/// The node's practice katas, which ones were passed, and how to open the next one.
fn practice_lines(app: &App, node: &Node) -> Vec<Line<'static>> {
    if node.remedial.is_empty() {
        return Vec::new();
    }
    let passed = node
        .remedial
        .iter()
        .filter(|practice| app.profile.practice_done(&practice.id))
        .count();
    let total = node.remedial.len();
    let mut lines = vec![
        Line::from(""),
        Line::from(
            format!(
                "🔁 Practice: {passed} of {total} passed · [F] opens the next one (+{} practice XP each, the node is unchanged)",
                dojo_core::REMEDIAL_XP
            )
            .bold()
            .magenta(),
        ),
    ];
    for practice in &node.remedial {
        let mark = if app.profile.practice_done(&practice.id) {
            "✓"
        } else {
            "·"
        };
        lines.push(Line::from(format!(
            "  {mark} {} — {}",
            practice.title, practice.summary
        )));
    }
    lines
}

/// What to do next, as numbered steps that depend on whether the kata was started.
/// A workspace folder as the learner reads it: `~ws/rust/p1/control-flow-workout`.
pub(crate) fn short_path(app: &App, dir: &std::path::Path) -> String {
    match dir.strip_prefix(app.workspace.root()) {
        Ok(relative) => format!(
            "~ws/{}",
            relative
                .to_string_lossy()
                .replace(std::path::MAIN_SEPARATOR, "/")
        ),
        Err(_) => dir.display().to_string(),
    }
}

fn kata_steps(dir: &str, exists: bool, language: KataLanguage) -> Vec<Line<'static>> {
    if !exists {
        return vec![
            Line::from("👉 How to start".bold().yellow()),
            Line::from("1. Press [Enter] to create your kata folder with the starter code."),
            Line::from("2. Then press [O] to open it in your editor."),
        ];
    }
    vec![
        Line::from("👉 What to do".bold().yellow()),
        Line::from(format!("1. Press [O] to open {dir}")),
        Line::from(match language {
            KataLanguage::Rust => {
                "2. Edit src/lib.rs. Each function that still has todo!(...) is yours to write:"
            }
            KataLanguage::Java => {
                "2. Edit the classes in src/main/java. Each method that still throws UnsupportedOperationException(\"todo ...\") is yours to write:"
            }
            KataLanguage::Bash => {
                "2. Edit the .sh scripts in the kata folder. Each one that still prints \"todo: ...\" and exits is yours to write:"
            }
            KataLanguage::Docker => {
                "2. Edit the Dockerfile (and compose.yaml when the kata has one). Lines marked \"todo\" are yours to write:"
            }
            KataLanguage::Sql => {
                "2. Edit the .sql files in the kata folder. Each one that holds only a \"-- todo: ...\" comment is yours to write:"
            }
            KataLanguage::Python => {
                "2. Edit the .py modules in the kata folder. Each function that still raises NotImplementedError(\"todo ...\") is yours to write:"
            }
            KataLanguage::Kubernetes => {
                "2. Edit the .yaml manifests in the kata folder. Lines marked \"todo\" are yours to write:"
            }
            KataLanguage::DevOps => {
                "2. Edit the workflows, .tf files and rule files in the kata folder. Lines marked \"todo\" are yours to write:"
            }
            KataLanguage::Go => {
                "2. Edit the .go files in the kata folder (not the _test.go ones). Each function that still calls panic(\"todo ...\") is yours to write:"
            }
            KataLanguage::Cpp => {
                "2. Edit the .cpp and .hpp files in the kata folder (not tests/). Each function that still throws std::logic_error(\"todo ...\") is yours to write:"
            }
            KataLanguage::Aws => {
                "2. Edit the templates, policies, rules or .py modules in the kata folder. Lines marked \"todo\" and functions that still raise NotImplementedError(\"todo ...\") are yours to write:"
            }
            KataLanguage::TypeScript => {
                "2. Edit the .ts modules in the kata folder. Each function that still throws new Error(\"todo ...\") and each type marked todo is yours to write:"
            }
            KataLanguage::Web => {
                "2. Edit the .html, .css and .js files in the kata folder. Each function that still throws new Error(\"todo ...\") and each part marked todo is yours to write:"
            }
            KataLanguage::React => {
                "2. Edit the .tsx components and .ts hooks in the kata folder. Each one that still throws new Error(\"todo ...\") is yours to write:"
            }
            KataLanguage::CSharp => {
                "2. Edit the .cs files in the kata folder (not tests/). Each method that still throws NotImplementedException(\"todo ...\") is yours to write:"
            }
        }),
        Line::from(match language {
            KataLanguage::Rust => {
                "   todo!() is a placeholder that stops the program, so its tests fail until you replace it."
            }
            KataLanguage::Java => {
                "   that throw is a placeholder, so its tests fail until you replace it."
            }
            KataLanguage::Bash => {
                "   the tests run your scripts with bats, and shellcheck must find no warnings."
            }
            KataLanguage::Docker => {
                "   the dojo builds your image on Docker Desktop, runs it with no network, then checks it with bats and hadolint."
            }
            KataLanguage::Sql => {
                "   the tests run them on PostgreSQL 17 over fixture/; try them first with the play command in README.md."
            }
            KataLanguage::Python => {
                "   that raise is a placeholder; pytest runs the tests and ruff must find no mistakes."
            }
            KataLanguage::DevOps => {
                "   no cloud needed: actionlint, terraform validate and test, promtool and bats check them offline."
            }
            KataLanguage::Kubernetes => {
                "   no cluster needed: the dojo renders them, validates them against the Kubernetes 1.36 schemas and checks them with bats."
            }
            KataLanguage::Go => {
                "   that panic is a placeholder; go test runs the tests with the race detector, and go vet and gofmt must be happy."
            }
            KataLanguage::Cpp => {
                "   that throw is a placeholder; GCC 16 builds it with warnings on, GoogleTest runs the tests under the sanitizers, and clang-tidy and clang-format must be happy."
            }
            KataLanguage::Aws => {
                "   no AWS account needed: cfn-lint, cfn-guard, an IAM policy evaluator and moto check your files offline."
            }
            KataLanguage::TypeScript => {
                "   that throw is a placeholder; tsc must find no type errors, then node:test runs the tests."
            }
            KataLanguage::Web => {
                "   the tests open your page in headless Chromium; axe-core and html-validate check it. To see it yourself, use the serve command in README.md."
            }
            KataLanguage::React => {
                "   that throw is a placeholder; tsc must find no type errors, then Testing Library renders your components in a jsdom page."
            }
            KataLanguage::CSharp => {
                "   that throw is a placeholder; the .NET 10 SDK builds the project with warnings as errors, then xUnit runs the tests."
            }
        }),
        Line::from("3. Save the file. The tests run by themselves and the result appears below."),
        Line::from(
            "4. When every test passes, the kata is done (+XP) and your solution is committed.",
        ),
    ]
}

/// The failure comes from code still to write: Rust's `todo!()`, or a Java kata's
/// `UnsupportedOperationException("todo ...")`, also when Spring wraps it.
fn is_placeholder(message: &str) -> bool {
    message.starts_with("not yet implemented")
        || message.starts_with("todo")
        || message.contains("UnsupportedOperationException: todo")
        || message.contains("NotImplementedError: todo")
}

/// One line per failing test, or the compiler output when the code does not build.
fn report_lines(report: &CheckReport) -> Vec<Line<'static>> {
    let mut lines = Vec::new();
    if report.outcome == CheckOutcome::CompileError || report.outcome == CheckOutcome::TimedOut {
        lines.push(Line::from(""));
        lines.extend(
            report
                .details
                .lines()
                .map(|line| Line::from(line.to_string().light_red())),
        );
        return lines;
    }
    for test in report.tests.iter().filter(|test| !test.passed) {
        let explanation = match test.message.as_deref() {
            Some(message) if is_placeholder(message) => "not written yet (still todo!)".to_string(),
            Some(message) => message.lines().collect::<Vec<_>>().join(" · "),
            None => "failed".to_string(),
        };
        lines.push(Line::from(vec![
            format!("✗ {}", test.name.replace('_', " ")).light_red(),
            format!(" — {explanation}").dark_gray(),
        ]));
    }
    lines
}

fn check_status_line(app: &App, key: &(String, String)) -> Line<'static> {
    if app.is_checking(&key.0, &key.1) {
        return Line::from("⏳ Checking in Docker…".cyan());
    }
    match app.check_history.get(key) {
        None => Line::from("🧪 No checks yet. Save a file or press [C].".dark_gray()),
        Some((record, attempts)) => {
            let label = format!(
                "🧪 Last check: {}/{} tests · {} · {attempts} attempt{}",
                record.passed_tests,
                record.total_tests,
                record.outcome.as_str().replace('_', " "),
                if *attempts == 1 { "" } else { "s" }
            );
            let color = if record.outcome == CheckOutcome::Passed {
                Color::Green
            } else {
                Color::LightRed
            };
            Line::from(Span::styled(label, Style::default().fg(color)))
        }
    }
}

fn render_summary(
    frame: &mut Frame,
    app: &App,
    track: &Track,
    phase: &Phase,
    node: &Node,
    area: Rect,
) {
    let (icon, style) = crate::nav_view::status_icon(app, track, node);
    let mut lines = vec![
        Line::from(vec![
            format!(
                "{} {} · {:?} · {} · ~{} min · ",
                phase.id.to_uppercase(),
                phase.title,
                node.kind,
                crate::nav_view::xp_label(app, track, node),
                node.estimated_minutes
            )
            .dark_gray(),
            Span::styled(icon, style),
        ]),
        Line::from(""),
        Line::from(node.summary.as_str()),
        Line::from(""),
        Line::from(
            format!(
                "Objectives: {}",
                node.objectives
                    .iter()
                    .map(|o| o.text.as_str())
                    .collect::<Vec<_>>()
                    .join(" · ")
            )
            .dark_gray(),
        ),
    ];
    if app.profile.is_placed_out(&track.id, &node.id) {
        let exam = app
            .profile
            .belt_exam(&track.id)
            .and_then(|id| track.node(id))
            .map_or("the Belt Exam".to_string(), |exam| exam.title.clone());
        lines.insert(
            1,
            Line::from(
                format!("⏭ Placed out by the placement test. {exam} confirms it; you can still study it now.")
                    .cyan(),
            ),
        );
    }
    let paragraph = Paragraph::new(lines)
        .wrap(Wrap { trim: true })
        .block(titled(format!(" 📖 {} ", node.title)));
    frame.render_widget(paragraph, area);
}

pub(crate) fn labelled<'a>(label: &str, text: &'a str, color: Color) -> Line<'a> {
    Line::from(vec![
        Span::styled(
            label.to_string(),
            Style::default().fg(color).add_modifier(Modifier::BOLD),
        ),
        Span::raw(text),
    ])
}

// ---- footer & selector ------------------------------------------------------

fn render_footer(frame: &mut Frame, app: &App, area: Rect) {
    let text = app
        .status_message
        .clone()
        .unwrap_or_else(|| crate::nav_view::footer_text(app));
    let mode = match app.mode {
        Mode::Learner => "",
        Mode::Dev => " · DEV MODE",
    };
    let title = format!(
        " Bridge: {}{mode} ",
        crate::bridge_picker::language_name(&app.profile.settings.bridge_from)
    );
    let footer = Paragraph::new(text).block(titled(title));
    frame.render_widget(footer, area);
}

fn render_track_selector(frame: &mut Frame, app: &App, area: Rect) {
    let popup = centered(area, 86, 80);
    frame.render_widget(Clear, popup);
    let career = app
        .profile
        .settings
        .target_career
        .as_deref()
        .and_then(|id| app.catalog.careers.iter().find(|career| career.id == id));
    // Group headers, then their tracks; the highlight follows `selector_cursor`.
    let mut items: Vec<ListItem> = Vec::new();
    let mut selected = None;
    for (group, tracks) in app.selector_groups() {
        items.push(ListItem::new(Line::from(
            format!("▾ {group} ({})", tracks.len()).bold().cyan(),
        )));
        for index in tracks {
            if index == app.selector_cursor {
                selected = Some(items.len());
            }
            let track = &app.catalog.tracks[index];
            let stage = career.and_then(|career| career.first_stage_with_track(&track.id));
            items.push(selector_item(
                app,
                track,
                index == app.active_track_index(),
                stage,
            ));
        }
    }
    let career_note = career
        .map(|career| {
            let tracks = app
                .catalog
                .tracks
                .iter()
                .filter(|track| career.first_stage_with_track(&track.id).is_some())
                .count();
            format!("· 🎯 {} ({tracks} tracks) ", career.title)
        })
        .unwrap_or_default();
    let filter = if app.selector_started_only {
        "started only"
    } else {
        "all"
    };
    let title = format!(
        " 🥋 Tracks — {} available {career_note}· [Tab] {filter} · [Enter] open · [Esc] back ",
        app.catalog.tracks.len(),
    );
    let list = List::new(items)
        .block(
            Block::default()
                .borders(Borders::ALL)
                .title(title)
                .border_style(Style::default().fg(Color::Cyan)),
        )
        .highlight_style(
            Style::default()
                .bg(Color::Cyan)
                .fg(Color::Black)
                .add_modifier(Modifier::BOLD),
        )
        .highlight_symbol("👉 ");
    let mut state = ListState::default().with_selected(selected);
    frame.render_stateful_widget(list, popup, &mut state);
}

/// One row of the track selector. `career_stage` is the index of the first stage of the
/// target career that asks for this track, if any.
fn selector_item<'a>(
    app: &App,
    track: &'a Track,
    is_active: bool,
    career_stage: Option<usize>,
) -> ListItem<'a> {
    let completed = app.profile.completed_count(track);
    let marker = if is_active { "● " } else { "  " };
    let mut spans = vec![
        Span::raw("  "),
        Span::raw(marker),
        Span::raw(format!("{} ", track.icon)),
        format!("{:<32} ", track.name).bold().cyan(),
        format!("[{:<26}] ", track.category).magenta(),
        format!(
            "{completed}/{} nodes ({:>4} XP)",
            track.node_count(),
            app.profile.track_xp(track)
        )
        .white(),
    ];
    if let Some(stage) = career_stage {
        spans.push(format!("  🎯 career stage {}", stage + 1).yellow().bold());
    }
    ListItem::new(Line::from(spans))
}

pub(crate) fn centered(area: Rect, width_percent: u16, height_percent: u16) -> Rect {
    let [_, middle, _] = Layout::vertical([
        Constraint::Percentage((100 - height_percent) / 2),
        Constraint::Percentage(height_percent),
        Constraint::Percentage((100 - height_percent) / 2),
    ])
    .areas(area);
    let [_, center, _] = Layout::horizontal([
        Constraint::Percentage((100 - width_percent) / 2),
        Constraint::Percentage(width_percent),
        Constraint::Percentage((100 - width_percent) / 2),
    ])
    .areas(middle);
    center
}

pub(crate) fn titled<'a>(title: impl Into<Line<'a>>) -> Block<'a> {
    Block::default().borders(Borders::ALL).title(title)
}

/// The language a kata is written in, as the learner reads it.
pub fn language_label(language: KataLanguage) -> &'static str {
    match language {
        KataLanguage::Rust => "Rust",
        KataLanguage::Java => "Java",
        KataLanguage::Bash => "Bash",
        KataLanguage::Docker => "Dockerfile",
        KataLanguage::Sql => "SQL",
        KataLanguage::Python => "Python",
        KataLanguage::Kubernetes => "Kubernetes manifests",
        KataLanguage::DevOps => "DevOps files",
        KataLanguage::Go => "Go",
        KataLanguage::TypeScript => "TypeScript",
        KataLanguage::Cpp => "C++",
        KataLanguage::Aws => "AWS templates",
        KataLanguage::Web => "HTML, CSS and JavaScript",
        KataLanguage::React => "React",
        KataLanguage::CSharp => "C#",
    }
}

/// For a kata in several languages: the one shown and how to switch (D079).
fn kata_language_line(node: &Node, kata: &Kata) -> Vec<Line<'static>> {
    let languages = node.kata_languages();
    let Some(current) = kata.variant.as_deref() else {
        return Vec::new();
    };
    let others = languages
        .iter()
        .filter(|language| **language != current)
        .map(|language| crate::bridge_picker::language_name(language))
        .collect::<Vec<_>>()
        .join(", ");
    vec![
        Line::from(vec![
            format!(
                "🌐 Kata language: {}",
                crate::bridge_picker::language_name(current)
            )
            .bold()
            .cyan(),
            format!(" · [L] switch to {others}. Any language completes the kata.").dark_gray(),
        ]),
        Line::from(""),
    ]
}

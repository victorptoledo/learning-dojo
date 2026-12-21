//! Drawing of the navigation of D090: the top bar of tabs, the track tree with its
//! sections, the detail of rows that are not nodes, the footer of the selected row's
//! actions, and the global screens (settings, reviews, key list).

use crate::app::App;
use crate::settings_actions::{SettingsRow, Tab, settings_rows};
use crate::theme::THEMES;
use crate::tree::{Section, TreeRow};
use crate::ui::{centered, titled};
use dojo_core::{Node, NodeKind, Phase, Track, TrackVersion, VersionSupport};
use ratatui::{
    Frame,
    layout::{Constraint, Layout, Rect},
    style::{Color, Modifier, Style, Stylize},
    text::{Line, Span},
    widgets::{Clear, List, ListItem, ListState, Paragraph, Wrap},
};

// ---- icons --------------------------------------------------------------------

/// `text` padded with spaces to `width` terminal columns (emoji take two).
fn pad(text: &str, width: usize) -> String {
    let used = Span::raw(text).width();
    format!("{text}{}", " ".repeat(width.saturating_sub(used)))
}

/// Where the learner is with a node: done, placed out, being built, locked, being
/// checked, started or open.
pub fn status_icon(app: &App, track: &Track, node: &Node) -> (&'static str, Style) {
    let simple = app.simple_icons();
    let pick = |emoji: &'static str, symbol: &'static str| if simple { symbol } else { emoji };
    if app.profile.is_completed(&track.id, &node.id) {
        (
            "✓",
            Style::default()
                .fg(Color::Green)
                .add_modifier(Modifier::BOLD),
        )
    } else if app.profile.is_placed_out(&track.id, &node.id) {
        (pick("⏭", "»"), Style::default().fg(Color::Cyan))
    } else if node.under_construction() {
        (pick("🚧", "~"), Style::default().fg(Color::DarkGray))
    } else if !app.profile.is_unlocked(track, node) {
        (pick("🔒", "×"), Style::default().fg(Color::DarkGray))
    } else if app.is_checking(&track.id, &node.id) {
        (pick("⏳", "…"), Style::default().fg(Color::Cyan))
    } else if kata_started(app, track, node) {
        ("◐", Style::default().fg(Color::Yellow))
    } else {
        ("○", Style::default().fg(Color::Yellow))
    }
}

/// The kind of a node: lesson, kata, checkpoint, the belt exam, quiz or project.
pub fn kind_icon(app: &App, track: &Track, node: &Node) -> (&'static str, Color) {
    let simple = app.simple_icons();
    let pick = |emoji: &'static str, symbol: &'static str| if simple { symbol } else { emoji };
    if is_belt_exam(app, track, node) {
        return (pick("🏆", "★"), Color::Magenta);
    }
    match node.kind {
        NodeKind::Lesson => (pick("📖", "≡"), Color::Blue),
        NodeKind::Kata => (pick("🥋", "λ"), Color::Magenta),
        NodeKind::Checkpoint => (pick("📋", "▣"), Color::Yellow),
        NodeKind::Quiz => (pick("❓", "?"), Color::Blue),
        NodeKind::Project => (pick("🛠", "#"), Color::Magenta),
    }
}

/// The Belt Exam a placement assigned, or the track's last checkpoint.
pub fn is_belt_exam(app: &App, track: &Track, node: &Node) -> bool {
    if app.profile.belt_exam(&track.id) == Some(node.id.as_str()) {
        return true;
    }
    node.kind == NodeKind::Checkpoint
        && track
            .phases
            .last()
            .and_then(|phase| phase.nodes.last())
            .is_some_and(|last| last.id == node.id)
}

pub(crate) fn kata_started(app: &App, track: &Track, node: &Node) -> bool {
    node.kata.is_some()
        && track
            .container_of(&node.id)
            .is_some_and(|phase| app.chosen_dir(track, phase, node).exists())
}

/// XP shown beside a node: what it gave once done (nothing for 0), what it gives now.
pub fn xp_label(app: &App, track: &Track, node: &Node) -> String {
    if app.profile.is_completed(&track.id, &node.id) {
        match app.profile.earned_xp(&track.id, &node.id) {
            0 => String::new(),
            xp => format!("{xp} XP"),
        }
    } else {
        format!("+{} XP", app.profile.xp_for(&track.id, node))
    }
}

fn section_icon(app: &App, section: Section) -> &'static str {
    let simple = app.simple_icons();
    match (section, simple) {
        (Section::Versions, false) => "🏷",
        (Section::Versions, true) => "v",
        (Section::Sidequests, false) => "⚔",
        (Section::Exams, false) => "📝",
        (Section::Interview, false) => "🎤",
        (Section::Placement, false) => "🎯",
        (Section::Sidequests, true) => "+",
        (Section::Exams, true) => "?",
        (Section::Interview, true) => ">",
        (Section::Placement, true) => "^",
    }
}

fn section_title(section: Section) -> &'static str {
    match section {
        Section::Versions => "Versions",
        Section::Sidequests => "Sidequests",
        Section::Exams => "Practice exams",
        Section::Interview => "Interview prep",
        Section::Placement => "Placement test",
    }
}

// ---- tree ---------------------------------------------------------------------

pub fn tree_items<'a>(app: &'a App, width: u16) -> Vec<ListItem<'a>> {
    let track = app.active_track();
    app.tree
        .rows()
        .iter()
        .map(|row| match *row {
            TreeRow::Phase { phase } => phase_item(app, track, phase),
            TreeRow::Node { phase, node } => match track.phase_at(phase) {
                Some(phase) => node_item(app, track, &phase.nodes[node]),
                None => ListItem::new(""),
            },
            TreeRow::Divider => ListItem::new(Line::from(
                "─".repeat(usize::from(width.saturating_sub(4))).dark_gray(),
            )),
            TreeRow::Section(section) => section_item(app, track, section),
            TreeRow::Item { section, index } => section_entry(app, section, index),
        })
        .collect()
}

fn phase_progress(app: &App, track: &Track, phase: &Phase) -> Span<'static> {
    let done = phase
        .nodes
        .iter()
        .filter(|node| app.profile.is_completed(&track.id, &node.id))
        .count();
    let total = phase.nodes.len();
    if total == 0 {
        return "no nodes yet".dark_gray();
    }
    if done == total {
        return format!("✓ {done}/{total}").green();
    }
    let locked = phase
        .nodes
        .iter()
        .all(|node| !app.profile.is_unlocked(track, node));
    if locked && done == 0 {
        let lock = if app.simple_icons() { "×" } else { "🔒" };
        return format!("{lock} 0/{total}").dark_gray();
    }
    format!("{done}/{total}").yellow()
}

fn phase_item<'a>(app: &App, track: &Track, index: usize) -> ListItem<'a> {
    let Some(phase) = track.phase_at(index) else {
        return ListItem::new("");
    };
    let arrow = if app.tree.is_phase_open(index) {
        "▾"
    } else {
        "▸"
    };
    if let Some(version) = version_at(app, track, index) {
        return ListItem::new(Line::from(vec![
            format!("  {arrow} {}", version.name).bold().cyan(),
            format!("  {}", support_label(version)).dark_gray(),
            Span::raw("  "),
            phase_progress(app, track, phase),
        ]));
    }
    ListItem::new(Line::from(vec![
        format!("{arrow} {} {}", phase.id.to_uppercase(), phase.title)
            .bold()
            .cyan(),
        Span::raw("  "),
        phase_progress(app, track, phase),
    ]))
}

/// The version whose header is row `index` of the tree, if it is one.
fn version_at<'a>(app: &App, track: &'a Track, index: usize) -> Option<&'a TrackVersion> {
    if !app.tree.is_version(index) {
        return None;
    }
    track.versions.get(index - track.phases.len())
}

/// `LTS · until 2028-04`, `Edition`, `ISO standard`.
fn support_label(version: &TrackVersion) -> String {
    let kind = match version.support {
        VersionSupport::Lts => "LTS",
        VersionSupport::Supported => "Supported",
        VersionSupport::Edition => "Edition",
        VersionSupport::Standard => "ISO standard",
    };
    match &version.support_until {
        Some(until) => format!("{kind} · until {until}"),
        None => kind.to_string(),
    }
}

fn node_item<'a>(app: &App, track: &Track, node: &'a Node) -> ListItem<'a> {
    let (status, style) = status_icon(app, track, node);
    let (kind, kind_color) = kind_icon(app, track, node);
    ListItem::new(Line::from(vec![
        Span::raw("   "),
        Span::styled(pad(status, 2), style),
        Span::styled(pad(kind, 2), Style::default().fg(kind_color)),
        Span::raw(" "),
        Span::styled(node.title.as_str(), style),
        format!("  {}", xp_label(app, track, node)).dark_gray(),
    ]))
}

fn section_item<'a>(app: &App, track: &Track, section: Section) -> ListItem<'a> {
    let arrow = match (section.has_items(), app.tree.is_section_open(section)) {
        (false, _) => " ",
        (true, true) => "▾",
        (true, false) => "▸",
    };
    let note = match section {
        Section::Sidequests => {
            let quests = app.sidequests_for(&track.id);
            let badges = quests
                .iter()
                .filter(|quest| quest.is_done(&app.profile))
                .count();
            format!("🏅 {badges}/{}", quests.len())
        }
        Section::Versions => track.versions.len().to_string(),
        Section::Exams => app.exams_for(&track.id).len().to_string(),
        Section::Interview | Section::Placement => String::new(),
    };
    ListItem::new(Line::from(vec![
        format!(
            "{arrow} {} {}",
            section_icon(app, section),
            section_title(section)
        )
        .bold(),
        format!("  {note}").dark_gray(),
    ]))
}

fn section_entry<'a>(app: &App, section: Section, index: usize) -> ListItem<'a> {
    let track = app.active_track();
    match section {
        Section::Sidequests => {
            let Some(quest) = app.sidequests_for(&track.id).get(index).copied() else {
                return ListItem::new("");
            };
            let mut spans = vec![
                Span::raw(format!(
                    "   {} ",
                    crate::sidequest_view::status_mark(app, quest)
                )),
                format!("N{} ", quest.level).dark_gray(),
                Span::raw(quest.title.clone()),
            ];
            if quest.portfolio.is_some() {
                spans.push(" ★".cyan());
            }
            if quest.track_id != track.id {
                let owner = app
                    .catalog
                    .track(&quest.track_id)
                    .map_or(quest.track_id.clone(), |owner| owner.name.clone());
                spans.push(format!("  ↗ {owner}").dark_gray());
            }
            ListItem::new(Line::from(spans))
        }
        Section::Exams => {
            let Some(exam) = app.exams_for(&track.id).get(index).copied() else {
                return ListItem::new("");
            };
            ListItem::new(Line::from(vec![
                Span::raw(format!("   {} ", section_icon(app, Section::Exams))),
                Span::raw(exam.title.clone()),
            ]))
        }
        Section::Versions | Section::Interview | Section::Placement => ListItem::new(""),
    }
}

// ---- detail of rows that are not nodes ----------------------------------------

/// The right panel for a phase header, a section or a section item.
pub fn render_row_detail(frame: &mut Frame, app: &App, row: TreeRow, area: Rect) {
    let track = app.active_track();
    let (title, lines) = match row {
        TreeRow::Phase { phase } => phase_detail(app, track, phase),
        TreeRow::Section(section) => section_detail(app, track, section),
        TreeRow::Item {
            section: Section::Sidequests,
            ..
        } => match app.tree_sidequest() {
            Some(quest) => {
                let mut lines = crate::sidequest_view::detail_lines(app, quest);
                if quest.track_id != track.id {
                    lines.insert(
                        0,
                        Line::from(
                            format!(
                                "↗ A sidequest of {}; it also asks for {}.",
                                app.catalog
                                    .track(&quest.track_id)
                                    .map_or(quest.track_id.as_str(), |owner| owner.name.as_str()),
                                track.name
                            )
                            .cyan(),
                        ),
                    );
                }
                (format!(" ⚔ N{} · {} ", quest.level, quest.title), lines)
            }
            None => (String::from(" ⚔ "), Vec::new()),
        },
        TreeRow::Item {
            section: Section::Exams,
            ..
        } => match app.tree_exam() {
            Some(exam) => (
                format!(" 📝 {} ", exam.title),
                vec![
                    Line::from(format!(
                        "{} questions · {} min · pass at {} of 1000 · {} in the bank",
                        exam.questions_per_exam,
                        exam.duration_minutes,
                        exam.pass_score,
                        exam.questions.len()
                    )),
                    Line::from(""),
                    Line::from(format!("Study guide: {}", exam.source).dark_gray()),
                    Line::from(""),
                    Line::from("Every practice exam is also in the Exams tab [3].".dark_gray()),
                    Line::from(""),
                    Line::from("[Enter] opens it in the exam list; Enter again starts it.".green()),
                ],
            ),
            None => (String::from(" 📝 "), Vec::new()),
        },
        TreeRow::Item { .. } | TreeRow::Node { .. } | TreeRow::Divider => {
            (String::new(), Vec::new())
        }
    };
    let paragraph = Paragraph::new(lines)
        .wrap(Wrap { trim: false })
        .scroll((app.detail_scroll, 0))
        .block(titled(title));
    frame.render_widget(paragraph, area);
}

fn phase_detail(app: &App, track: &Track, index: usize) -> (String, Vec<Line<'static>>) {
    let Some(phase) = track.phase_at(index) else {
        return (String::new(), Vec::new());
    };
    let version = version_at(app, track, index);
    let mut lines = vec![Line::from(phase.goal.clone()), Line::from("")];
    if let Some(version) = version {
        lines.insert(
            1,
            Line::from(
                format!("Released {} · {}", version.released, support_label(version)).dark_gray(),
            ),
        );
    }
    for node in &phase.nodes {
        let (status, style) = status_icon(app, track, node);
        let (kind, kind_color) = kind_icon(app, track, node);
        lines.push(Line::from(vec![
            Span::styled(pad(status, 2), style),
            Span::styled(pad(kind, 2), Style::default().fg(kind_color)),
            Span::raw(format!(" {}", node.title)),
        ]));
    }
    let what = if version.is_some() {
        "version"
    } else {
        "phase"
    };
    if phase.nodes.is_empty() {
        lines.push(Line::from(
            format!("This {what} has no nodes yet.").dark_gray(),
        ));
    }
    lines.push(Line::from(""));
    let action = if app.tree.is_phase_open(index) {
        format!("[Enter] or [←] closes the {what}.")
    } else {
        format!("[Enter] or [→] opens the {what}.")
    };
    lines.push(Line::from(action.green()));
    let title = match version {
        Some(version) => format!(
            " {} {} ",
            section_icon(app, Section::Versions),
            version.name
        ),
        None => format!(" {} {} ", phase.id.to_uppercase(), phase.title),
    };
    (title, lines)
}

fn section_detail(app: &App, track: &Track, section: Section) -> (String, Vec<Line<'static>>) {
    let lines = match section {
        Section::Versions => vec![
            Line::from(format!(
                "The main track teaches the newest {} release. Each version covers what that release added, what it lacks next to the newest one and how to move on from it.",
                track.name
            )),
            Line::from(
                "Version nodes give track XP; they are not part of checkpoints, the Belt Exam or the placement test."
                    .dark_gray(),
            ),
            Line::from(""),
            Line::from("[Enter] opens or closes the list.".green()),
        ],
        Section::Sidequests => vec![
            Line::from(format!(
                "Optional projects that use {}: +{} sidequest XP per stage and a badge, never a belt.",
                track.name,
                dojo_core::SIDEQUEST_STAGE_XP
            )),
            Line::from(
                "A project that asks for several tracks shows in each of them (↗).".dark_gray(),
            ),
            Line::from(""),
            Line::from("[Enter] opens or closes the list.".green()),
        ],
        Section::Exams => vec![
            Line::from(format!(
                "Certification practice exams related to {}.",
                track.name
            )),
            Line::from("They are also in the Exams tab [3] with every other exam.".dark_gray()),
            Line::from(""),
            Line::from("[Enter] opens or closes the list.".green()),
        ],
        Section::Interview => vec![
            Line::from(format!(
                "A mock interview with questions from {}.",
                track.name
            )),
            Line::from(
                "You rate each answer; [P] inside copies a prompt for an AI interviewer."
                    .dark_gray(),
            ),
            Line::from(""),
            Line::from("[Enter] starts it (also [I]).".green()),
        ],
        Section::Placement => vec![
            Line::from("Already know part of this track? Test out of the early phases."),
            Line::from(
                "Nodes you pass are marked ⏭ until the Belt Exam confirms them.".dark_gray(),
            ),
            Line::from(""),
            Line::from("[Enter] starts the placement test (also [P]).".green()),
        ],
    };
    (
        format!(
            " {} {} ",
            section_icon(app, section),
            section_title(section)
        ),
        lines,
    )
}

// ---- footer -------------------------------------------------------------------

/// The keys that act on the selected row, then the ones that always work.
pub fn footer_text(app: &App) -> String {
    let track = app.active_track();
    let mut keys: Vec<String> = Vec::new();
    match app.tree.current() {
        Some(TreeRow::Phase { phase }) => {
            let what = if app.tree.is_version(phase) {
                "version"
            } else {
                "phase"
            };
            keys.push(if app.tree.is_phase_open(phase) {
                format!("[Enter/←] Close {what}")
            } else {
                format!("[Enter/→] Open {what}")
            });
        }
        Some(TreeRow::Node { .. }) => {
            if let Some((_, node)) = app.tree.selected(track) {
                keys.extend(node_keys(app, track, node));
            }
        }
        Some(TreeRow::Section(section)) if section.has_items() => {
            keys.push(if app.tree.is_section_open(section) {
                "[Enter/←] Close".into()
            } else {
                "[Enter/→] Open".into()
            });
        }
        Some(TreeRow::Section(Section::Interview)) => {
            keys.push("[Enter] Start the interview".into())
        }
        Some(TreeRow::Section(_)) => keys.push("[Enter] Start the placement test".into()),
        Some(TreeRow::Item {
            section: Section::Sidequests,
            ..
        }) => {
            keys.push("[Enter] Start or open".into());
            keys.push("[C] Check the stage".into());
            keys.push("[A] AI review".into());
            if app
                .tree_sidequest()
                .is_some_and(|quest| quest.portfolio.is_some() && quest.is_done(&app.profile))
            {
                keys.push("[U] Publish kit".into());
            }
        }
        Some(TreeRow::Item { .. }) => keys.push("[Enter] Open the exam".into()),
        Some(TreeRow::Divider) | None => {}
    }
    keys.push("[?] All keys".into());
    keys.push("[M] Tracks".into());
    keys.push("[Esc] Quit".into());
    keys.join(" | ")
}

fn node_keys(app: &App, track: &Track, node: &Node) -> Vec<String> {
    let mut keys = Vec::new();
    let has_kata = app.chosen_kata(&track.id, node).is_some();
    match node.kind {
        NodeKind::Checkpoint => {
            keys.push("[Q] Quiz".into());
            keys.push("[Enter] Open kata".into());
            keys.push("[C] Check".into());
        }
        _ if has_kata => {
            keys.push("[Enter] Open in editor".into());
            keys.push("[C] Check".into());
        }
        _ => {
            keys.push("[Enter] Read".into());
            if node.quiz.is_some() {
                keys.push("[Q] Quiz".into());
            }
        }
    }
    if let Some(total) = node.kata.as_ref().map(|kata| kata.hints.len())
        && let Some(label) = crate::mentor_actions::hint_key_label(
            app.profile.hints_revealed(&track.id, &node.id),
            total,
            app.profile.is_completed(&track.id, &node.id),
        )
    {
        keys.push(label);
    }
    if !node.remedial.is_empty() {
        keys.push("[F] Practice".into());
    }
    if !node.kata_variants.is_empty() {
        keys.push("[L] Language".into());
    }
    if has_kata {
        keys.push("[A] AI review".into());
    }
    keys
}

// ---- top bar --------------------------------------------------------------------

/// Tabs on the left, streak and XP on the right; below them, where the learner is and
/// the belt bar.
pub fn render_top_bar(frame: &mut Frame, app: &App, area: Rect) {
    let [tabs_line, path_line] =
        Layout::vertical([Constraint::Length(1), Constraint::Length(1)]).areas(area);
    let due: usize = app.due_by_track().iter().map(|(_, due)| due).sum();
    let review = if due > 0 {
        format!("2 Review ·{due}")
    } else {
        "2 Review".to_string()
    };
    let tabs = [
        (Tab::Track, "1 Track".to_string()),
        (Tab::Review, review),
        (Tab::Exams, "3 Exams".to_string()),
        (Tab::Career, "4 Career".to_string()),
        (Tab::Search, "5 / Search".to_string()),
        (Tab::Settings, ", Settings".to_string()),
    ];
    let current = app.current_tab();
    let mut spans = vec![" ⛩ Dojo  ".bold()];
    for (tab, label) in tabs {
        let label = format!(" {label} ");
        spans.push(if tab == current {
            Span::styled(
                label,
                Style::default()
                    .fg(Color::Black)
                    .bg(Color::Cyan)
                    .add_modifier(Modifier::BOLD),
            )
        } else {
            label.dark_gray()
        });
        spans.push(Span::raw(" "));
    }
    let [left, right] =
        Layout::horizontal([Constraint::Min(10), Constraint::Length(36)]).areas(tabs_line);
    frame.render_widget(Paragraph::new(Line::from(spans)), left);
    let streak = Line::from(vec![
        "🔥 ".red(),
        format!("{} days", app.profile.streak_on(App::today())).yellow(),
        " · ".dark_gray(),
        format!("{} XP", app.profile.total_xp).green().bold(),
        format!(
            " · 🔁 {} · ⚔ {} ",
            app.profile.practice_xp, app.profile.sidequest_xp
        )
        .dark_gray(),
    ])
    .right_aligned();
    frame.render_widget(Paragraph::new(streak), right);

    let track = app.active_track();
    let mut path = vec![
        Span::raw(format!(" {} ", track.icon)),
        track.name.clone().bold(),
    ];
    if let Some((phase, node)) = app.tree.selected(track) {
        path.push(format!(" › {} › ", phase.label()).dark_gray());
        path.push(Span::raw(node.title.clone()));
    } else if let Some(phase) = app.tree.selected_phase(track) {
        path.push(format!(" › {}", phase.label()).dark_gray());
    }
    let [path_area, belt_area] =
        Layout::horizontal([Constraint::Min(10), Constraint::Length(52)]).areas(path_line);
    frame.render_widget(Paragraph::new(Line::from(path)), path_area);
    frame.render_widget(
        Paragraph::new(belt_line(app, track).right_aligned()),
        belt_area,
    );
}

fn belt_line(app: &App, track: &Track) -> Line<'static> {
    let xp = app.profile.track_xp(track);
    let current = app.profile.current_belt(track);
    let name = current.map_or("No belt".to_string(), |belt| belt.name.clone());
    let floor = current.map_or(0, |belt| belt.required_xp);
    match app.profile.next_belt(track) {
        Some(next) => {
            let span = (next.required_xp - floor).max(1);
            let filled = ((xp.saturating_sub(floor) * 10) / span).min(10) as usize;
            Line::from(vec![
                format!("🥋 {name} ").yellow(),
                format!("{}{}", "▰".repeat(filled), "▱".repeat(10 - filled)).magenta(),
                format!(" {xp}/{} XP → {} ", next.required_xp, next.name).dark_gray(),
            ])
        }
        None => Line::from(vec![
            format!("🥋 {name} ").yellow(),
            format!("{xp} XP (highest belt!) ").dark_gray(),
        ]),
    }
}

// ---- global screens -------------------------------------------------------------

pub fn render_settings(frame: &mut Frame, app: &App, area: Rect) {
    let popup = centered(area, 80, 70);
    frame.render_widget(Clear, popup);
    let [list_area, detail_area] =
        Layout::horizontal([Constraint::Percentage(45), Constraint::Percentage(55)]).areas(popup);
    let settings = &app.profile.settings;
    let items: Vec<ListItem> = settings_rows()
        .into_iter()
        .map(|row| match row {
            SettingsRow::Theme(index) => {
                let theme = &THEMES[index];
                let mark = if settings.theme == theme.id {
                    "●"
                } else {
                    " "
                };
                ListItem::new(format!(" {mark} 🎨 {}", theme.name))
            }
            SettingsRow::SimpleIcons => ListItem::new(format!(
                "   ▣ Tree icons: {}",
                if settings.simple_icons {
                    "one-column symbols"
                } else {
                    "emoji"
                }
            )),
            SettingsRow::Bridge => ListItem::new(format!(
                "   🌉 Bridge language: {}",
                crate::bridge_picker::language_name(&settings.bridge_from)
            )),
            SettingsRow::Editor => ListItem::new(format!("   ✏ Editor: {}", app.editor.command())),
            SettingsRow::Workspace => ListItem::new(format!(
                "   📁 Workspace: {}",
                app.workspace.root().display()
            )),
        })
        .collect();
    let list = List::new(items)
        .block(titled(" ⚙ Settings "))
        .highlight_style(
            Style::default()
                .bg(Color::DarkGray)
                .add_modifier(Modifier::BOLD),
        );
    let mut state = ListState::default().with_selected(Some(app.settings_cursor));
    frame.render_stateful_widget(list, list_area, &mut state);

    let lines: Vec<Line> = match settings_rows()[app.settings_cursor] {
        SettingsRow::Theme(index) => {
            let theme = &THEMES[index];
            vec![
                Line::from(theme.description),
                Line::from(""),
                Line::from(vec![
                    "✓ done  ".green(),
                    "◐ started  ".yellow(),
                    "🔒 locked  ".dark_gray(),
                    "▾ P1 Fundamentals  ".cyan().bold(),
                    "✗ failed test".red(),
                ]),
                Line::from(""),
                Line::from(if settings.theme == theme.id {
                    "● In use, saved in your profile.".green()
                } else {
                    "[Enter] uses it now and saves it in your profile.".green()
                }),
                Line::from(
                    "Themes other than Dojo night need a terminal with true colour.".dark_gray(),
                ),
            ]
        }
        SettingsRow::SimpleIcons => vec![
            Line::from("Emoji draw best in Windows Terminal and most modern terminals."),
            Line::from(
                "Choose one-column symbols if they look misaligned: ≡ lesson, λ kata, ▣ checkpoint, ★ belt exam.",
            ),
            Line::from(""),
            Line::from("[Enter] switches.".green()),
        ],
        SettingsRow::Bridge => vec![
            Line::from("Lessons compare each topic with the language you already know."),
            Line::from(""),
            Line::from("[Enter] picks another language (also [B]).".green()),
        ],
        SettingsRow::Editor | SettingsRow::Workspace => vec![Line::from(
            "Set in config.toml next to the dojo; restart the dojo after changing it.",
        )],
    };
    let mut lines = lines;
    lines.push(Line::from(""));
    lines.push(Line::from(
        "[↑/↓] Move · [Enter] Choose · [Esc] Back".dark_gray(),
    ));
    frame.render_widget(
        Paragraph::new(lines)
            .wrap(Wrap { trim: false })
            .block(titled(" ")),
        detail_area,
    );
}

pub fn render_reviews(frame: &mut Frame, app: &App, area: Rect) {
    let popup = centered(area, 70, 60);
    frame.render_widget(Clear, popup);
    let due = app.due_by_track();
    let total: usize = due.iter().map(|(_, count)| count).sum();
    if due.is_empty() {
        let lines = vec![
            Line::from("🔁 Nothing to review today in any track."),
            Line::from(""),
            Line::from("Questions of the lessons and checkpoints you finish come back here on the days they are due.".dark_gray()),
            Line::from(""),
            Line::from("[Esc] Back".dark_gray()),
        ];
        frame.render_widget(
            Paragraph::new(lines)
                .wrap(Wrap { trim: false })
                .block(titled(" 🔁 Review today ")),
            popup,
        );
        return;
    }
    let items: Vec<ListItem> = due
        .iter()
        .map(|(index, count)| {
            let track = &app.catalog.tracks[*index];
            ListItem::new(Line::from(vec![
                Span::raw(format!(" {} ", track.icon)),
                format!("{:<34}", track.name).bold(),
                format!("{count} due").yellow(),
            ]))
        })
        .collect();
    let list = List::new(items)
        .block(titled(format!(
            " 🔁 Review today · {total} questions in {} tracks · [Enter] review · [Esc] back ",
            due.len()
        )))
        .highlight_style(
            Style::default()
                .bg(Color::DarkGray)
                .add_modifier(Modifier::BOLD),
        )
        .highlight_symbol("▶ ");
    let mut state = ListState::default().with_selected(Some(app.reviews_cursor));
    frame.render_stateful_widget(list, popup, &mut state);
}

const HELP: &[(&str, &[(&str, &str)])] = &[
    (
        "Track tree",
        &[
            ("↑/↓", "move"),
            ("←/→", "close or open a phase or section"),
            (
                "Enter",
                "open a lesson or kata, open or close a header, start a section",
            ),
            ("Space", "mark a node done (dev mode for katas)"),
            ("M", "switch track"),
        ],
    ),
    (
        "Selected node",
        &[
            ("Q", "quiz"),
            ("C", "check the kata (or the sidequest stage)"),
            ("O", "open the kata folder in the editor"),
            ("H", "open the next hint (costs XP)"),
            ("F", "practice kata"),
            ("L", "kata language"),
            (
                "A",
                "lesson exercise: write and self-check · kata or sidequest: AI review prompt",
            ),
            (
                "U",
                "finished portfolio sidequest (★): write the kit to publish it on GitHub",
            ),
            ("PgUp/PgDn", "scroll the right panel"),
        ],
    ),
    (
        "Track shortcuts",
        &[
            ("S", "sidequests"),
            ("I", "mock interview"),
            ("P", "placement test"),
            ("R", "review this track's due questions"),
        ],
    ),
    (
        "Tabs",
        &[
            ("1", "track"),
            ("2", "review today, every track"),
            ("3 or X", "practice exams"),
            ("4 or G", "careers"),
            ("5 or /", "study a topic"),
            (",", "settings: theme, icons, bridge (B)"),
            ("?", "this list"),
            ("Esc", "back, or quit from the track"),
        ],
    ),
];

pub fn render_help(frame: &mut Frame, area: Rect) {
    let popup = centered(area, 70, 80);
    frame.render_widget(Clear, popup);
    let mut lines = Vec::new();
    for (group, keys) in HELP {
        lines.push(Line::from(group.to_string().bold().cyan()));
        for (key, what) in *keys {
            lines.push(Line::from(vec![
                format!("  {key:<10}").yellow().bold(),
                Span::raw(what.to_string()),
            ]));
        }
        lines.push(Line::from(""));
    }
    lines.push(Line::from("[Esc] or [?] closes this list.".dark_gray()));
    frame.render_widget(
        Paragraph::new(lines)
            .wrap(Wrap { trim: false })
            .block(titled(" ⌨ All keys ")),
        popup,
    );
}

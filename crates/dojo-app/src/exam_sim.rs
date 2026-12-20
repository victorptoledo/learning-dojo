//! X: a mock certification exam. Questions come from `content/exams/<id>.yaml`, weighted by
//! the exam's domains; the learner answers within the time limit, can go back and change
//! answers, and only sees the score (0 to 1000, with the pass mark) and the explanations
//! at the end. Nothing is recorded in the progress.

use crate::app::{App, Screen};
use crate::ui::centered;
use dojo_core::{Exam, ExamResult};
use ratatui::Frame;
use ratatui::layout::Rect;
use ratatui::style::{Color, Style, Stylize};
use ratatui::text::Line;
use ratatui::widgets::{Block, Borders, Clear, Paragraph, Wrap};
use std::time::{Duration, Instant};

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ExamStage {
    Picking { cursor: usize },
    Running,
    Done,
}

/// What the next press of the same key would do.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Confirm {
    Finish,
    Quit,
}

#[derive(Debug)]
pub struct ExamSession {
    pub stage: ExamStage,
    /// Index of the exam in the catalog, once chosen.
    pub exam: Option<usize>,
    /// Indexes into the exam's questions, in the order asked.
    pub picked: Vec<usize>,
    pub answers: Vec<Option<usize>>,
    pub index: usize,
    pub started: Option<Instant>,
    pub result: Option<ExamResult>,
    pub confirm: Option<Confirm>,
    pub scroll: u16,
    pub timed_out: bool,
}

impl ExamSession {
    fn remaining(&self, exam: &Exam) -> Duration {
        let total = Duration::from_secs(u64::from(exam.duration_minutes) * 60);
        self.started
            .map_or(total, |start| total.saturating_sub(start.elapsed()))
    }
}

fn clock(duration: Duration) -> String {
    let secs = duration.as_secs();
    format!("{:02}:{:02}", secs / 60, secs % 60)
}

fn seed() -> u64 {
    std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map_or(1, |d| d.as_nanos() as u64)
}

impl App {
    /// X on the track view: choose an exam and start it.
    pub fn open_exam(&mut self) {
        if self.catalog.exams.is_empty() {
            self.status_message = Some("📝 There are no practice exams in the content yet.".into());
            return;
        }
        self.exam = Some(ExamSession {
            stage: ExamStage::Picking { cursor: 0 },
            exam: None,
            picked: Vec::new(),
            answers: Vec::new(),
            index: 0,
            started: None,
            result: None,
            confirm: None,
            scroll: 0,
            timed_out: false,
        });
        self.screen = Screen::Exam;
        self.status_message = None;
    }

    /// Enter on an exam of the track tree: the exam list opens on it.
    pub fn open_exam_on(&mut self, exam_id: &str) {
        self.open_exam();
        let index = self
            .catalog
            .exams
            .iter()
            .position(|exam| exam.id == exam_id);
        if let (Some(session), Some(index)) = (&mut self.exam, index) {
            session.stage = ExamStage::Picking { cursor: index };
        }
    }

    pub fn close_exam(&mut self) {
        self.exam = None;
        self.screen = Screen::TrackView;
    }

    /// Esc: leaves at once outside the exam; during the exam it asks to press Esc again.
    pub fn exam_escape(&mut self) {
        let Some(session) = &mut self.exam else {
            return;
        };
        if session.stage == ExamStage::Running && session.confirm != Some(Confirm::Quit) {
            session.confirm = Some(Confirm::Quit);
            return;
        }
        self.close_exam();
    }

    pub fn exam_up(&mut self) {
        let count = self.catalog.exams.len();
        match &mut self.exam {
            Some(ExamSession {
                stage: ExamStage::Picking { cursor },
                ..
            }) => {
                *cursor = (*cursor + count - 1) % count;
            }
            Some(
                session @ ExamSession {
                    stage: ExamStage::Done,
                    ..
                },
            ) => {
                session.scroll = session.scroll.saturating_sub(2);
            }
            _ => {}
        }
    }

    pub fn exam_down(&mut self) {
        let count = self.catalog.exams.len();
        match &mut self.exam {
            Some(ExamSession {
                stage: ExamStage::Picking { cursor },
                ..
            }) => {
                *cursor = (*cursor + 1) % count;
            }
            Some(
                session @ ExamSession {
                    stage: ExamStage::Done,
                    ..
                },
            ) => {
                session.scroll = session.scroll.saturating_add(2);
            }
            _ => {}
        }
    }

    /// Enter: starts the chosen exam, or goes to the next question.
    pub fn exam_enter(&mut self) {
        let Some(session) = &mut self.exam else {
            return;
        };
        match session.stage {
            ExamStage::Picking { cursor } => {
                let Some(exam) = self.catalog.exams.get(cursor) else {
                    return;
                };
                let picked = exam.pick(seed());
                if picked.is_empty() {
                    return;
                }
                session.answers = vec![None; picked.len()];
                session.picked = picked;
                session.exam = Some(cursor);
                session.index = 0;
                session.started = Some(Instant::now());
                session.stage = ExamStage::Running;
            }
            ExamStage::Running => self.exam_step(1),
            ExamStage::Done => {}
        }
    }

    /// Moves to the next (`1`) or previous (`-1`) question.
    pub fn exam_step(&mut self, direction: i32) {
        let Some(session) = &mut self.exam else {
            return;
        };
        if session.stage != ExamStage::Running {
            return;
        }
        session.confirm = None;
        let last = session.picked.len().saturating_sub(1);
        session.index = if direction > 0 {
            (session.index + 1).min(last)
        } else {
            session.index.saturating_sub(1)
        };
    }

    /// 1 to 4: marks an option for the current question (the same key again clears it).
    pub fn exam_answer(&mut self, option: usize) {
        let Some(session) = &mut self.exam else {
            return;
        };
        if session.stage != ExamStage::Running || option > 3 {
            return;
        }
        session.confirm = None;
        let slot = &mut session.answers[session.index];
        *slot = if *slot == Some(option) {
            None
        } else {
            Some(option)
        };
    }

    /// F: finishes the exam; the first press warns about unanswered questions.
    pub fn exam_finish(&mut self) {
        let Some(session) = &mut self.exam else {
            return;
        };
        if session.stage != ExamStage::Running {
            return;
        }
        if session.confirm != Some(Confirm::Finish) {
            session.confirm = Some(Confirm::Finish);
            return;
        }
        self.grade_exam(false);
    }

    /// Called every tick: ends the exam when the time is up.
    pub fn poll_exam(&mut self) {
        let expired = match (&self.exam, self.exam.as_ref().and_then(|s| s.exam)) {
            (Some(session), Some(index)) if session.stage == ExamStage::Running => self
                .catalog
                .exams
                .get(index)
                .is_some_and(|exam| session.remaining(exam).is_zero()),
            _ => false,
        };
        if expired {
            self.grade_exam(true);
        }
    }

    fn grade_exam(&mut self, timed_out: bool) {
        let Some(session) = &mut self.exam else {
            return;
        };
        let Some(exam) = session.exam.and_then(|index| self.catalog.exams.get(index)) else {
            return;
        };
        session.result = Some(exam.grade(&session.picked, &session.answers));
        session.stage = ExamStage::Done;
        session.timed_out = timed_out;
        session.confirm = None;
        session.scroll = 0;
    }
}

const LETTERS: [char; 4] = ['A', 'B', 'C', 'D'];

pub fn render_exam(frame: &mut Frame, app: &App, area: Rect) {
    let Some(session) = &app.exam else {
        return;
    };
    let popup = centered(area, 86, 88);
    frame.render_widget(Clear, popup);
    let exam = session.exam.and_then(|index| app.catalog.exams.get(index));
    let title = exam.map_or("Practice exams", |exam| exam.title.as_str());
    let block = Block::default()
        .borders(Borders::ALL)
        .title(format!(" 📝 {title} "))
        .border_style(Style::default().fg(Color::Yellow));
    let inner = block.inner(popup);
    frame.render_widget(block, popup);
    let mut lines: Vec<Line> = Vec::new();
    match session.stage {
        ExamStage::Picking { cursor } => {
            lines.push(Line::from("Which exam do you want to practise?".bold()));
            lines.push(Line::from(""));
            for (index, exam) in app.catalog.exams.iter().enumerate() {
                let marker = if index == cursor { "▶ " } else { "  " };
                let line = Line::from(format!(
                    "{marker}{} ({} questions, {} min, pass mark {}/1000)",
                    exam.title, exam.questions_per_exam, exam.duration_minutes, exam.pass_score
                ));
                lines.push(if index == cursor {
                    line.cyan().bold()
                } else {
                    line
                });
            }
            lines.push(Line::from(""));
            lines.push(Line::from(
                "Questions are drawn by domain weight. You see the score and the explanations only at the end. The score is the share of correct answers on a 0 to 1000 scale; the real exam scales its scores differently, so treat it as an estimate.".dark_gray(),
            ));
            lines.push(Line::from(""));
            lines.push(Line::from("[↑/↓] Choose | [Enter] Start | [Esc] Cancel"));
        }
        ExamStage::Running => {
            let (Some(exam), Some(&question_index)) = (exam, session.picked.get(session.index))
            else {
                return;
            };
            let question = &exam.questions[question_index];
            let remaining = session.remaining(exam);
            let answered = session.answers.iter().filter(|a| a.is_some()).count();
            let time = format!("⏱ {}", clock(remaining));
            lines.push(Line::from(
                format!(
                    "Question {}/{} · answered {answered} · {} · {time}",
                    session.index + 1,
                    session.picked.len(),
                    question.domain
                )
                .dark_gray(),
            ));
            lines.push(Line::from(""));
            lines.push(Line::from(question.prompt.clone().bold()));
            lines.push(Line::from(""));
            for (number, option) in question.options.iter().enumerate() {
                let chosen = session.answers[session.index] == Some(number);
                let text = format!(
                    "{} [{}] {}  {}",
                    if chosen { "●" } else { "○" },
                    number + 1,
                    LETTERS[number],
                    option
                );
                lines.push(if chosen {
                    Line::from(text).cyan().bold()
                } else {
                    Line::from(text)
                });
            }
            lines.push(Line::from(""));
            match session.confirm {
                Some(Confirm::Finish) => {
                    let blank = session.answers.len() - answered;
                    lines.push(Line::from(
                        format!("Finish now? {blank} unanswered. Press [F] again to grade, any other key to keep going.").yellow().bold(),
                    ));
                }
                Some(Confirm::Quit) => lines.push(Line::from(
                    "Abandon the exam without a score? Press [Esc] again to leave, any other key to keep going.".yellow().bold(),
                )),
                None => lines.push(Line::from(
                    "[1-4] Answer | [←/→ or P/N] Previous/next | [F] Finish | [Esc] Abandon",
                )),
            }
        }
        ExamStage::Done => {
            let (Some(exam), Some(result)) = (exam, &session.result) else {
                return;
            };
            let verdict = if result.passed {
                "PASSED ✅"
            } else {
                "NOT PASSED ❌"
            };
            let headline = format!(
                "{verdict}  {}/1000 (pass mark {}) · {}/{} correct",
                result.score, exam.pass_score, result.correct, result.total
            );
            lines.push(Line::from(if result.passed {
                headline.green().bold()
            } else {
                headline.red().bold()
            }));
            if session.timed_out {
                lines.push(Line::from(
                    "Time ran out; unanswered questions count as wrong.".yellow(),
                ));
            }
            lines.push(Line::from(""));
            lines.push(Line::from("By domain:".bold()));
            for domain in &result.by_domain {
                let percent = (domain.correct * 100)
                    .checked_div(domain.total)
                    .unwrap_or(0);
                let line = Line::from(format!(
                    "  {percent:>3}%  {}/{}  {}",
                    domain.correct, domain.total, domain.domain
                ));
                lines.push(if percent >= 70 {
                    line.green()
                } else {
                    line.red()
                });
            }
            lines.push(Line::from(""));
            lines.push(Line::from(
                "Review of the questions you missed or left blank:".bold(),
            ));
            let mut missed = 0;
            for (slot, &question_index) in session.picked.iter().enumerate() {
                let question = &exam.questions[question_index];
                let given = session.answers[slot];
                if given == Some(question.answer) {
                    continue;
                }
                missed += 1;
                lines.push(Line::from(""));
                lines.push(Line::from(
                    format!("{}. {}", slot + 1, question.prompt).bold(),
                ));
                lines.push(Line::from(
                    format!(
                        "   Your answer: {}",
                        given.map_or("(blank)".to_string(), |g| format!(
                            "{} {}",
                            LETTERS[g], question.options[g]
                        ))
                    )
                    .red(),
                ));
                lines.push(Line::from(
                    format!(
                        "   Correct: {} {}",
                        LETTERS[question.answer], question.options[question.answer]
                    )
                    .green(),
                ));
                lines.push(Line::from(
                    format!("   {}", question.explanation).dark_gray(),
                ));
            }
            if missed == 0 {
                lines.push(Line::from("Nothing missed. 🥋".green()));
            }
            lines.push(Line::from(""));
            lines.push(Line::from("[↑/↓] Scroll | [Esc] Close"));
        }
    }
    frame.render_widget(
        Paragraph::new(lines)
            .wrap(Wrap { trim: false })
            .scroll((session.scroll, 0)),
        inner,
    );
}

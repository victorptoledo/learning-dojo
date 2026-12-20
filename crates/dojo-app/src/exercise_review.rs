//! A on a lesson whose ANSWER.md is written: the learner compares the answer with what a good
//! answer covers, one criterion at a time, and rates it. The criteria stay hidden until the
//! answer exists, so they check the answer instead of dictating it. The summary says what to
//! add, and P still copies a review prompt for an AI, with the self-ratings. Nothing is
//! recorded in the progress.

use crate::ai_prompt_actions::ANSWER_FILE;
use crate::app::{App, Screen};
use crate::interview_sim::Rating;
use crate::review_prompt;
use crate::ui::centered;
use ratatui::Frame;
use ratatui::layout::Rect;
use ratatui::style::{Color, Style, Stylize};
use ratatui::text::Line;
use ratatui::widgets::{Block, Borders, Clear, Paragraph, Wrap};
use std::fs;
use std::path::PathBuf;

/// Lines of the answer shown above the criteria; the whole answer is in the file.
const ANSWER_PREVIEW_LINES: usize = 12;

#[derive(Debug, Clone)]
pub struct ExerciseReview {
    pub track_id: String,
    pub node_id: String,
    pub title: String,
    pub task: String,
    pub criteria: Vec<String>,
    pub answer: String,
    pub answer_file: PathBuf,
    /// One rating per criterion already judged, in order.
    pub ratings: Vec<Rating>,
}

impl ExerciseReview {
    pub fn done(&self) -> bool {
        self.ratings.len() >= self.criteria.len()
    }

    /// The criteria rated partly or missed, with their rating: what to add to the answer.
    pub fn to_improve(&self) -> Vec<(&String, Rating)> {
        self.criteria
            .iter()
            .zip(&self.ratings)
            .filter(|(_, rating)| **rating != Rating::Covered)
            .map(|(criterion, rating)| (criterion, *rating))
            .collect()
    }
}

impl App {
    /// Opens the self-review of a written answer.
    pub(crate) fn open_exercise_review(&mut self, review: ExerciseReview) {
        self.exercise_review = Some(review);
        self.screen = Screen::ExerciseReview;
        self.status_message = None;
    }

    /// 1, 2 or 3: rates the current criterion.
    pub fn exercise_review_rate(&mut self, rating: Rating) {
        if let Some(review) = &mut self.exercise_review
            && !review.done()
        {
            review.ratings.push(rating);
        }
    }

    /// Backspace: undoes the last rating.
    pub fn exercise_review_undo(&mut self) {
        if let Some(review) = &mut self.exercise_review {
            review.ratings.pop();
        }
    }

    /// W: opens ANSWER.md again to improve the answer.
    pub fn exercise_review_open_answer(&mut self) {
        let Some(path) = self.exercise_review.as_ref().map(|r| r.answer_file.clone()) else {
            return;
        };
        self.status_message = Some(match self.editor.open_file(&path) {
            Ok(()) => format!(
                "✍ {} is open: improve your answer, save, then press [A] on the lesson to check it again.",
                path.display()
            ),
            Err(error) => format!("✍ Improve your answer in {} ({error}).", path.display()),
        });
    }

    /// P: the AI review prompt, with the answer as it is in the file now and the self-ratings.
    pub fn exercise_review_prompt(&mut self) {
        let Some(review) = &self.exercise_review else {
            return;
        };
        let Some(track) = self.catalog.track(&review.track_id) else {
            return;
        };
        let (Some(phase), Some(node)) = (
            track.container_of(&review.node_id),
            track.node(&review.node_id),
        ) else {
            return;
        };
        let Some(exercise) = &node.exercise else {
            return;
        };
        let answer = fs::read_to_string(&review.answer_file)
            .ok()
            .as_deref()
            .and_then(review_prompt::answer_from)
            .unwrap_or_else(|| review.answer.clone());
        let prompt =
            review_prompt::lesson_prompt(track, phase, node, exercise, &answer, &review.ratings);
        let node_id = review.node_id.clone();
        self.status_message = Some(self.deliver_prompt(&node_id, &prompt, ""));
    }

    pub fn close_exercise_review(&mut self) {
        self.exercise_review = None;
        self.screen = Screen::TrackView;
    }

    /// The review of the selected lesson's exercise, when its ANSWER.md has an answer.
    pub(crate) fn exercise_review_for(
        track_id: &str,
        node: &dojo_core::Node,
        dir: &std::path::Path,
    ) -> Result<ExerciseReview, PathBuf> {
        let answer_file = dir.join(ANSWER_FILE);
        let exercise = node.exercise.as_ref().ok_or_else(|| answer_file.clone())?;
        match fs::read_to_string(&answer_file)
            .ok()
            .as_deref()
            .and_then(review_prompt::answer_from)
        {
            Some(answer) => Ok(ExerciseReview {
                track_id: track_id.to_string(),
                node_id: node.id.clone(),
                title: node.title.clone(),
                task: exercise.task.trim().to_string(),
                criteria: exercise.criteria.clone(),
                answer,
                answer_file,
                ratings: Vec::new(),
            }),
            None => Err(answer_file),
        }
    }
}

fn mark(rating: Rating) -> &'static str {
    match rating {
        Rating::Covered => "✅",
        Rating::Partly => "◐",
        Rating::Missed => "✗",
    }
}

pub fn render_exercise_review(frame: &mut Frame, app: &App, area: Rect) {
    let Some(review) = &app.exercise_review else {
        return;
    };
    let popup = centered(area, 84, 84);
    frame.render_widget(Clear, popup);
    let block = Block::default()
        .borders(Borders::ALL)
        .title(format!(" ✍ Check your answer: {} ", review.title))
        .border_style(Style::default().fg(Color::Cyan));
    let inner = block.inner(popup);
    frame.render_widget(block, popup);

    let mut lines: Vec<Line> = vec![
        Line::from(review.task.clone().bold()),
        Line::from(""),
        Line::from("Your answer:".dark_gray()),
    ];
    let answer_lines: Vec<&str> = review.answer.lines().collect();
    for line in answer_lines.iter().take(ANSWER_PREVIEW_LINES) {
        lines.push(Line::from(format!("  {line}")));
    }
    if answer_lines.len() > ANSWER_PREVIEW_LINES {
        lines.push(Line::from(
            format!("  … the rest is in {ANSWER_FILE}").dark_gray(),
        ));
    }
    lines.push(Line::from(""));
    lines.push(Line::from("A good answer covers:".green().bold()));
    for (index, criterion) in review.criteria.iter().enumerate() {
        let line = match review.ratings.get(index) {
            Some(rating) => Line::from(format!("  {} {criterion}", mark(*rating))),
            None if index == review.ratings.len() => {
                Line::from(format!("  ▶ {criterion}")).cyan().bold()
            }
            None => Line::from(format!("  · {criterion}")).dark_gray(),
        };
        lines.push(line);
    }
    lines.push(Line::from(""));
    if review.done() {
        let to_improve = review.to_improve();
        if to_improve.is_empty() {
            lines.push(Line::from(
                "Your answer covers every point. [P] asks an AI to check it for mistakes too."
                    .green(),
            ));
        } else {
            lines.push(Line::from("Add to your answer:".yellow().bold()));
            for (criterion, rating) in to_improve {
                lines.push(Line::from(format!("  {} {criterion}", mark(rating))));
            }
            lines.push(Line::from(
                "Reread the lesson for these points, improve ANSWER.md ([W]) and check it again with [A]."
                    .dark_gray(),
            ));
        }
        lines.push(Line::from(""));
        lines.push(Line::from(
            "Practice only: nothing was recorded in your progress.".dark_gray(),
        ));
        lines.push(Line::from(
            "[W] Improve the answer | [P] AI review prompt (with your ratings) | [⌫] Undo | [Esc] Close",
        ));
    } else {
        lines.push(Line::from(format!(
            "Point {}/{}: does your answer cover it?",
            review.ratings.len() + 1,
            review.criteria.len()
        )));
        lines.push(Line::from(
            "[1] Yes   [2] Partly   [3] No   | [⌫] Undo | [W] Open the answer | [Esc] Close",
        ));
    }
    if let Some(message) = &app.status_message {
        lines.push(Line::from(""));
        lines.push(Line::from(message.clone().yellow()));
    }
    frame.render_widget(Paragraph::new(lines).wrap(Wrap { trim: false }), inner);
}

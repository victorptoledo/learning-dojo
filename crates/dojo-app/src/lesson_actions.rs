//! What the learner can do with a lesson: read it and take its quiz.

use crate::app::{App, NodeKey, Screen, checkpoint_missing_part};
use crate::quiz_session::{QuizSession, fresh_seed};
use chrono::Utc;
use dojo_core::{Evidence, Node, QuizAttempt, QuizScore, RETRY_PAUSE_MINUTES, Refusal};

impl App {
    /// Enter on a lesson: opens its document in the editor.
    pub(crate) fn open_lesson_document(&mut self) {
        let track = self.active_track();
        let Some((_, node)) = self.tree.selected(track) else {
            return;
        };
        if node.under_construction() {
            self.status_message = Some(crate::app::refusal_message(Refusal::UnderConstruction));
            return;
        }
        let Some(file) = node.lesson_file.clone() else {
            return;
        };
        self.status_message = Some(match self.editor.open_file(&file) {
            Ok(()) => format!(
                "Opened the lesson in `{}`. When you are ready, press [Q] for the quiz.",
                self.editor.command()
            ),
            Err(error) => format!("⚠ {error}. The lesson is also shown here; [Q] starts the quiz."),
        });
    }

    /// Q on a lesson: opens its quiz.
    pub fn start_lesson_quiz(&mut self) {
        let track = self.active_track();
        let Some((_, node)) = self.tree.selected(track) else {
            return;
        };
        if let Some(message) = quiz_blocker(node) {
            self.status_message = Some(message);
            return;
        }
        let Some(quiz) = node.quiz.clone() else {
            self.status_message =
                Some("Only lessons have a quiz. Katas are checked with [C].".to_string());
            return;
        };
        let unlocked = self.profile.is_unlocked(track, node);
        let key: NodeKey = (track.id.clone(), node.id.clone());
        if unlocked
            && let Some(opens) = self
                .quiz_history
                .get(&key)
                .and_then(|attempt| attempt.retry_blocked_until(Utc::now()))
        {
            self.status_message = Some(retry_pause_message(opens, self.quiz_misses.get(&key)));
            return;
        }
        // In a phase not reached yet the quiz is practice: it is shown, never recorded.
        let session = if unlocked {
            QuizSession::new(&track.id, &node.id, &node.title, quiz)
        } else {
            QuizSession::practice(&format!("Practice: {}", node.title), quiz)
        };
        self.quiz = Some(session.shuffled(fresh_seed()));
        self.screen = Screen::Quiz;
        self.status_message = None;
    }

    /// Esc during a quiz. Before the first answer, and in a practice quiz or a review,
    /// nothing is recorded. After it, the explanations already shown would let a retry
    /// pass by memory, so leaving counts as an attempt: failed, unless every question
    /// was answered and the score passes.
    pub fn abandon_quiz(&mut self) {
        let Some(session) = self.quiz.take() else {
            return;
        };
        self.screen = Screen::TrackView;
        let answered = session.answered();
        if session.practice || session.is_review() || answered == 0 {
            self.status_message = Some("Quiz closed. Nothing was recorded.".to_string());
            return;
        }
        let total = session.quiz.questions.len();
        let score = if answered == total {
            session.quiz.score(session.correct)
        } else {
            QuizScore {
                correct: session.correct,
                total: total as u32,
                passed: false,
            }
        };
        let outcome = self.record_attempt(&session, score);
        self.status_message = Some(if score.passed {
            outcome
        } else {
            format!(
                "Quiz left after {answered} of {total} answers: it counts as an attempt. {outcome}"
            )
        });
    }

    /// Enter on the score screen: records the attempt and completes the lesson on a pass.
    pub fn close_finished_quiz(&mut self) {
        let Some(session) = self.quiz.take() else {
            return;
        };
        self.screen = Screen::TrackView;
        let Some(score) = session.score() else {
            return;
        };
        if session.practice {
            self.status_message = Some(format!(
                "🎯 Practice: {}/{} correct. Nothing was recorded.",
                score.correct, score.total
            ));
            return;
        }
        if session.is_review() {
            self.status_message = Some(self.close_review(&session));
            return;
        }
        self.status_message = Some(self.record_attempt(&session, score));
    }

    /// Stores an attempt at a lesson or checkpoint quiz and applies what follows from it.
    /// Returns the text for the status line.
    fn record_attempt(&mut self, session: &QuizSession, score: QuizScore) -> String {
        let key: NodeKey = (session.track_id.clone(), session.node_id.clone());
        let attempt = QuizAttempt {
            track_id: session.track_id.clone(),
            node_id: session.node_id.clone(),
            score,
            taken_at: Utc::now(),
        };
        if let Err(error) = self.store.append_quiz_attempt(&attempt) {
            return format!("⚠ Could not save the quiz: {error}");
        }
        self.quiz_history.insert(key, attempt);
        self.quiz_outcome(session, score)
    }

    fn quiz_outcome(&mut self, session: &QuizSession, score: QuizScore) -> String {
        let summary = format!("{}/{} correct", score.correct, score.total);
        if !score.passed {
            let missed_skills = session.missed_skills();
            let revoked =
                self.revoke_missed_skills(&session.track_id, &session.node_id, &missed_skills);
            let topics = session.missed_topics(|skill| self.skill_title(skill));
            let reread = if topics.is_empty() {
                String::new()
            } else {
                format!(" Reread: {}.", topics.join("; "))
            };
            self.quiz_misses
                .insert((session.track_id.clone(), session.node_id.clone()), topics);
            return format!(
                "📝 {summary} — {} needed.{reread} The quiz opens again in {RETRY_PAUSE_MINUTES} minutes.{revoked}",
                session.quiz.needed()
            );
        }
        let decision = self
            .catalog
            .track(&session.track_id)
            .and_then(|track| Some((track, track.node(&session.node_id)?)))
            .map(|(track, node)| {
                let key = (track.id.clone(), node.id.clone());
                let evidence = self.evidence_for(&key, node, Evidence::Quiz(score));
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
        match decision {
            Some(Ok(event)) => format!(
                "✅ Quiz passed: {summary}.{}",
                self.record_completion(event)
            ),
            Some(Err(Refusal::AlreadyCompleted)) | None => {
                format!("✅ Quiz passed again: {summary}.")
            }
            Some(Err(Refusal::NotPassed)) if missing_part.is_some() => {
                format!(
                    "✅ Quiz passed: {summary}. {}",
                    missing_part.unwrap_or_default()
                )
            }
            Some(Err(refusal)) => format!("{summary}. {}", crate::app::refusal_message(refusal)),
        }
    }
}

impl App {
    /// The title of a skill of the taxonomy, if it is known.
    pub(crate) fn skill_title(&self, skill: &str) -> Option<String> {
        self.catalog
            .skills
            .get(skill)
            .map(|known| known.title.clone())
    }
}

/// The refusal shown when a failed quiz is retaken before the pause is over.
fn retry_pause_message(opens: chrono::DateTime<Utc>, topics: Option<&Vec<String>>) -> String {
    let at = opens.with_timezone(&chrono::Local).format("%H:%M");
    let reread = match topics {
        Some(topics) if !topics.is_empty() => format!(" Meanwhile, reread: {}.", topics.join("; ")),
        _ => " Meanwhile, reread the lesson ([Enter] opens it).".to_string(),
    };
    format!("⏳ The quiz opens again at {at}.{reread}")
}

/// Why the quiz of `node` cannot be taken right now, if it cannot.
fn quiz_blocker(node: &Node) -> Option<String> {
    node.under_construction()
        .then(|| crate::app::refusal_message(Refusal::UnderConstruction))
}

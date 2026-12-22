//! One run through a lesson quiz: current question, typed input, feedback and score.

use dojo_core::rng::SplitMix64;
use dojo_core::{Answer, Question, QuestionKind, Quiz, QuizScore};

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Stage {
    /// Waiting for an answer to the current question.
    Asking,
    /// The answer was checked; the explanation is on screen.
    Feedback { correct: bool },
    /// Every question was answered.
    Finished(QuizScore),
}

#[derive(Debug, Clone)]
pub struct QuizSession {
    pub track_id: String,
    pub node_id: String,
    pub title: String,
    pub quiz: Quiz,
    pub index: usize,
    pub correct: u32,
    /// What the learner typed for a text question.
    pub input: String,
    pub stage: Stage,
    /// Indexes of the questions answered wrong.
    pub missed: Vec<usize>,
    /// In a spaced review: the node each question comes from, by index. Empty for a
    /// lesson or checkpoint quiz.
    pub review_sources: Vec<String>,
    /// A practice quiz (a topic, or a lesson in a locked phase): nothing is recorded.
    pub practice: bool,
}

impl QuizSession {
    pub fn new(track_id: &str, node_id: &str, title: &str, quiz: Quiz) -> Self {
        Self {
            track_id: track_id.to_string(),
            node_id: node_id.to_string(),
            title: title.to_string(),
            quiz,
            index: 0,
            correct: 0,
            input: String::new(),
            stage: Stage::Asking,
            missed: Vec::new(),
            review_sources: Vec::new(),
            practice: false,
        }
    }

    /// A review of questions from several finished nodes of a track.
    pub fn review(track_id: &str, track_name: &str, quiz: Quiz, sources: Vec<String>) -> Self {
        Self {
            review_sources: sources,
            ..Self::new(track_id, "", &format!("Review: {track_name}"), quiz)
        }
    }

    /// A quiz whose result is only shown, never recorded.
    pub fn practice(title: &str, quiz: Quiz) -> Self {
        Self {
            practice: true,
            ..Self::new("", "", title, quiz)
        }
    }

    /// The same session with its questions and their options in a new order, so each
    /// attempt differs. Review sources follow their questions.
    pub fn shuffled(mut self, seed: u64) -> Self {
        let order = self.quiz.shuffle(&mut SplitMix64::new(seed));
        if !self.review_sources.is_empty() {
            self.review_sources = order
                .iter()
                .map(|&old| self.review_sources[old].clone())
                .collect();
        }
        self
    }

    pub fn is_review(&self) -> bool {
        !self.review_sources.is_empty()
    }

    pub fn question(&self) -> &Question {
        &self.quiz.questions[self.index]
    }

    pub fn is_text_question(&self) -> bool {
        matches!(self.question().kind, QuestionKind::Text { .. })
    }

    /// Picks option `number` (1-based, as typed on the keyboard) of a single-choice question.
    pub fn choose(&mut self, number: usize) {
        if self.stage != Stage::Asking || self.is_text_question() {
            return;
        }
        if let QuestionKind::SingleChoice { options, .. } = &self.question().kind
            && (1..=options.len()).contains(&number)
        {
            self.answer(&Answer::Choice(number - 1));
        }
    }

    pub fn type_char(&mut self, character: char) {
        if self.stage == Stage::Asking && self.is_text_question() {
            self.input.push(character);
        }
    }

    pub fn backspace(&mut self) {
        if self.stage == Stage::Asking {
            self.input.pop();
        }
    }

    /// Enter: submits a typed answer, or moves on after the feedback.
    pub fn confirm(&mut self) {
        match self.stage {
            Stage::Asking if self.is_text_question() && !self.input.trim().is_empty() => {
                let typed = Answer::Text(self.input.clone());
                self.answer(&typed);
            }
            Stage::Feedback { .. } => self.next(),
            Stage::Asking | Stage::Finished(_) => {}
        }
    }

    fn answer(&mut self, answer: &Answer) {
        let correct = self.question().is_correct(answer);
        if correct {
            self.correct += 1;
        } else {
            self.missed.push(self.index);
        }
        self.stage = Stage::Feedback { correct };
    }

    fn next(&mut self) {
        self.input.clear();
        if self.index + 1 < self.quiz.questions.len() {
            self.index += 1;
            self.stage = Stage::Asking;
        } else {
            self.stage = Stage::Finished(self.quiz.score(self.correct));
        }
    }

    /// Questions answered so far.
    pub fn answered(&self) -> usize {
        self.correct as usize + self.missed.len()
    }

    /// Skills of the questions answered wrong.
    pub fn missed_skills(&self) -> std::collections::HashSet<String> {
        self.missed
            .iter()
            .flat_map(|&index| self.quiz.questions[index].skills.iter().cloned())
            .collect()
    }

    /// What to reread after this attempt, one line per topic: the titles of the skills
    /// of the questions answered wrong, or the question itself when it names no skill.
    /// Repeated topics appear once, in the order they were missed.
    pub fn missed_topics(&self, skill_title: impl Fn(&str) -> Option<String>) -> Vec<String> {
        let mut topics: Vec<String> = Vec::new();
        for &index in &self.missed {
            let question = &self.quiz.questions[index];
            let found: Vec<String> = if question.skills.is_empty() {
                vec![shorten(&question.prompt, 80)]
            } else {
                question
                    .skills
                    .iter()
                    .map(|skill| skill_title(skill).unwrap_or_else(|| skill.clone()))
                    .collect()
            };
            for topic in found {
                if !topics.contains(&topic) {
                    topics.push(topic);
                }
            }
        }
        topics
    }

    pub fn score(&self) -> Option<QuizScore> {
        match self.stage {
            Stage::Finished(score) => Some(score),
            Stage::Asking | Stage::Feedback { .. } => None,
        }
    }
}

/// `text` on one line, cut at a word boundary to at most `max` characters.
fn shorten(text: &str, max: usize) -> String {
    let line = text.split_whitespace().collect::<Vec<_>>().join(" ");
    if line.chars().count() <= max {
        return line;
    }
    let mut cut = String::new();
    for word in line.split(' ') {
        if cut.chars().count() + word.chars().count() + 1 > max - 1 {
            break;
        }
        if !cut.is_empty() {
            cut.push(' ');
        }
        cut.push_str(word);
    }
    format!("{cut}…")
}

/// A different order on each run: the clock is the seed.
pub fn fresh_seed() -> u64 {
    std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map_or(0, |elapsed| elapsed.as_nanos() as u64)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn quiz() -> Quiz {
        Quiz {
            pass_percent: 50,
            questions: vec![
                Question {
                    id: "q1".into(),
                    prompt: "Pick b".into(),
                    code: None,
                    kind: QuestionKind::SingleChoice {
                        options: vec!["a".into(), "b".into()],
                        answer: 1,
                    },
                    explanation: String::new(),
                    skills: vec![],
                },
                Question {
                    id: "q2".into(),
                    prompt: "Type 42".into(),
                    code: None,
                    kind: QuestionKind::Text {
                        answers: vec!["42".into()],
                    },
                    explanation: String::new(),
                    skills: vec![],
                },
            ],
        }
    }

    #[test]
    fn a_shuffled_review_keeps_each_question_with_its_source_node() {
        let sources = vec!["rust.p0.a".to_string(), "rust.p0.b".to_string()];
        for seed in 0..8 {
            let session =
                QuizSession::review("rust", "Rust", quiz(), sources.clone()).shuffled(seed);
            for (question, source) in session.quiz.questions.iter().zip(&session.review_sources) {
                let expected = if question.id == "q1" {
                    "rust.p0.a"
                } else {
                    "rust.p0.b"
                };
                assert_eq!(source, expected, "seed {seed}");
            }
            assert_eq!(
                session.quiz.questions[0].id != "q1",
                session.review_sources[0] == "rust.p0.b"
            );
        }
    }

    #[test]
    fn answering_shows_feedback_then_moves_on_and_scores_at_the_end() {
        let mut session = QuizSession::new("rust", "rust.p0.setup", "Setup", quiz());

        session.choose(2);
        assert_eq!(session.stage, Stage::Feedback { correct: true });
        session.confirm();
        assert_eq!(session.index, 1);

        session.type_char('4');
        session.type_char('1');
        session.backspace();
        session.type_char('3');
        session.confirm();
        assert_eq!(session.stage, Stage::Feedback { correct: false });
        session.confirm();

        assert_eq!(
            session.score(),
            Some(QuizScore {
                correct: 1,
                total: 2,
                passed: true
            })
        );
    }

    #[test]
    fn missed_topics_name_skills_or_fall_back_to_the_question() {
        let mut quiz = quiz();
        quiz.questions[0].skills = vec!["rust.ownership".into(), "rust.unknown".into()];
        quiz.questions[1].prompt =
            "Type the number that the program prints after it reads the whole configuration file"
                .into();
        let mut session = QuizSession::new("rust", "rust.p0.setup", "Setup", quiz);
        session.choose(1);
        session.confirm();
        session.type_char('7');
        session.confirm();
        session.confirm();

        let topics = session.missed_topics(|skill| {
            (skill == "rust.ownership").then(|| "Ownership and moves".to_string())
        });

        assert_eq!(topics[0], "Ownership and moves");
        assert_eq!(topics[1], "rust.unknown", "an unknown skill keeps its id");
        assert!(topics[2].ends_with('…') && topics[2].chars().count() <= 80);
        assert!(topics[2].starts_with("Type the number"));
    }

    #[test]
    fn invalid_keys_are_ignored() {
        let mut session = QuizSession::new("rust", "rust.p0.setup", "Setup", quiz());

        session.choose(9);
        session.type_char('x');
        session.confirm();

        assert_eq!(session.stage, Stage::Asking);
        assert!(
            session.input.is_empty(),
            "typing does nothing on a choice question"
        );
    }

    #[test]
    fn an_empty_typed_answer_is_not_submitted() {
        let mut session = QuizSession::new("rust", "rust.p0.setup", "Setup", quiz());
        session.choose(1);
        session.confirm();

        session.type_char(' ');
        session.confirm();

        assert_eq!(session.stage, Stage::Asking);
    }
}

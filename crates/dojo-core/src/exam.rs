//! Practice exams for certifications: a bank of multiple-choice questions grouped in
//! domains with the exam's weights, drawn at random for a timed mock exam that is scored
//! from 0 to 1000 against a pass mark. Nothing here depends on a track.

use crate::rng::SplitMix64;

#[derive(Debug, Clone, PartialEq)]
pub struct ExamQuestion {
    pub id: String,
    /// Name of one of the exam's domains.
    pub domain: String,
    pub skill: String,
    pub difficulty: u8,
    pub prompt: String,
    pub options: Vec<String>,
    pub answer: usize,
    pub explanation: String,
}

#[derive(Debug, Clone, PartialEq)]
pub struct ExamDomain {
    pub name: String,
    /// Share of the exam in percent; the weights are relative, they need not add to 100.
    pub weight: f64,
}

#[derive(Debug, Clone, PartialEq)]
pub struct Exam {
    pub id: String,
    pub title: String,
    /// Official page of the exam (study guide).
    pub source: String,
    pub duration_minutes: u32,
    pub questions_per_exam: usize,
    /// Pass mark on the 0 to 1000 scale.
    pub pass_score: u32,
    /// Tracks whose tree also lists this exam; it is always in the global list (D090).
    pub tracks: Vec<String>,
    pub domains: Vec<ExamDomain>,
    pub questions: Vec<ExamQuestion>,
}

/// How the learner did in one domain.
#[derive(Debug, Clone, PartialEq)]
pub struct DomainResult {
    pub domain: String,
    pub correct: usize,
    pub total: usize,
}

/// A finished mock exam.
#[derive(Debug, Clone, PartialEq)]
pub struct ExamResult {
    pub correct: usize,
    pub total: usize,
    pub score: u32,
    pub passed: bool,
    pub by_domain: Vec<DomainResult>,
}

/// Score on the 0 to 1000 scale: the share of correct answers (the real exams scale their
/// scores in ways that are not public, so this is an approximation).
pub fn scaled_score(correct: usize, total: usize) -> u32 {
    if total == 0 {
        return 0;
    }
    ((correct * 1000) as f64 / total as f64).round() as u32
}

impl Exam {
    /// How many questions each domain gets in an exam of `count` questions, by weight.
    /// Uses the largest-remainder method so the quotas add up to `count`.
    fn quotas(&self, count: usize) -> Vec<usize> {
        let total_weight: f64 = self.domains.iter().map(|d| d.weight).sum();
        if total_weight <= 0.0 || self.domains.is_empty() {
            return vec![0; self.domains.len()];
        }
        let exact: Vec<f64> = self
            .domains
            .iter()
            .map(|d| count as f64 * d.weight / total_weight)
            .collect();
        let mut quotas: Vec<usize> = exact.iter().map(|x| x.floor() as usize).collect();
        let mut order: Vec<usize> = (0..quotas.len()).collect();
        order.sort_by(|&a, &b| {
            (exact[b] - exact[b].floor())
                .partial_cmp(&(exact[a] - exact[a].floor()))
                .unwrap_or(std::cmp::Ordering::Equal)
        });
        let missing = count.saturating_sub(quotas.iter().sum());
        for &index in order.iter().take(missing) {
            quotas[index] += 1;
        }
        quotas
    }

    /// Indexes into `questions` for one mock exam: each domain gets its share (as many as the
    /// bank has), a shortfall is filled from the other domains, and the order is shuffled.
    pub fn pick(&self, seed: u64) -> Vec<usize> {
        let mut rng = SplitMix64::new(seed);
        let count = self.questions_per_exam.min(self.questions.len());
        let quotas = self.quotas(count);
        let mut chosen: Vec<usize> = Vec::new();
        let mut leftovers: Vec<usize> = Vec::new();
        for (domain, quota) in self.domains.iter().zip(quotas) {
            let mut pool: Vec<usize> = (0..self.questions.len())
                .filter(|&i| self.questions[i].domain == domain.name)
                .collect();
            rng.shuffle(&mut pool);
            let take = quota.min(pool.len());
            chosen.extend(&pool[..take]);
            leftovers.extend(&pool[take..]);
        }
        rng.shuffle(&mut leftovers);
        let need = count.saturating_sub(chosen.len());
        chosen.extend(leftovers.into_iter().take(need));
        rng.shuffle(&mut chosen);
        chosen
    }

    /// Scores `answers` (the chosen option of each question, `None` when left blank).
    pub fn grade(&self, picked: &[usize], answers: &[Option<usize>]) -> ExamResult {
        let mut by_domain: Vec<DomainResult> = self
            .domains
            .iter()
            .map(|d| DomainResult {
                domain: d.name.clone(),
                correct: 0,
                total: 0,
            })
            .collect();
        let mut correct = 0;
        for (&index, answer) in picked.iter().zip(answers) {
            let question = &self.questions[index];
            let right = *answer == Some(question.answer);
            correct += usize::from(right);
            if let Some(entry) = by_domain.iter_mut().find(|e| e.domain == question.domain) {
                entry.total += 1;
                entry.correct += usize::from(right);
            }
        }
        let score = scaled_score(correct, picked.len());
        ExamResult {
            correct,
            total: picked.len(),
            score,
            passed: score >= self.pass_score,
            by_domain,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn exam() -> Exam {
        let question = |n: usize, domain: &str| ExamQuestion {
            id: format!("q{n}"),
            domain: domain.into(),
            skill: "s".into(),
            difficulty: 1,
            prompt: "p".into(),
            options: vec!["a".into(), "b".into(), "c".into(), "d".into()],
            answer: n % 4,
            explanation: "e".into(),
        };
        Exam {
            id: "x".into(),
            title: "X".into(),
            source: "https://example.com".into(),
            duration_minutes: 45,
            questions_per_exam: 10,
            pass_score: 700,
            tracks: vec![],
            domains: vec![
                ExamDomain {
                    name: "A".into(),
                    weight: 70.0,
                },
                ExamDomain {
                    name: "B".into(),
                    weight: 30.0,
                },
            ],
            questions: (0..20)
                .map(|n| question(n, if n < 8 { "A" } else { "B" }))
                .collect(),
        }
    }

    #[test]
    fn picks_by_weight_without_repeats() {
        let exam = exam();
        let picked = exam.pick(7);
        assert_eq!(picked.len(), 10);
        let in_a = picked
            .iter()
            .filter(|&&i| exam.questions[i].domain == "A")
            .count();
        assert_eq!(in_a, 7);
        let mut unique = picked.clone();
        unique.sort();
        unique.dedup();
        assert_eq!(unique.len(), 10);
        assert_ne!(exam.pick(1), exam.pick(2));
    }

    #[test]
    fn shortfall_is_filled_from_other_domains() {
        let mut exam = exam();
        exam.questions
            .retain(|q| q.domain != "A" || q.id == "q0" || q.id == "q1");
        let picked = exam.pick(3);
        assert_eq!(picked.len(), 10);
    }

    #[test]
    fn grades_against_the_pass_mark() {
        let exam = exam();
        let picked = exam.pick(5);
        let perfect: Vec<Option<usize>> = picked
            .iter()
            .map(|&i| Some(exam.questions[i].answer))
            .collect();
        let result = exam.grade(&picked, &perfect);
        assert_eq!((result.score, result.passed), (1000, true));
        let mut seven = perfect.clone();
        for answer in seven.iter_mut().skip(7) {
            *answer = None;
        }
        let result = exam.grade(&picked, &seven);
        assert_eq!(
            (result.correct, result.score, result.passed),
            (7, 700, true)
        );
        seven[0] = None;
        assert!(!exam.grade(&picked, &seven).passed);
        assert_eq!(result.by_domain.iter().map(|d| d.total).sum::<usize>(), 10);
    }
}
